// Kazi Health website: Jenkins declarative pipeline (Multibranch).
//
//   feature/* and pull requests   build + static checks + browser checks            (no deploy)
//   dev                           build + checks + deploy to  dev.kazihealthtechnologies.com        (automatic)
//   main                          build + checks + deploy to  staging.kazihealthtechnologies.com     (automatic)
//                                 then a manual approval, a production build of the same commit,
//                                 deploy to kazihealthtechnologies.com, and smoke tests
//
// Each environment is its own Cloudflare Pages project, so the dev and staging hosts are real custom domains.
// kazihealth.org is served by a redirect rule at Cloudflare (see infra/cloudflare/README.md); it is not a separate deploy.
//
// Jenkins credentials needed (type "Secret text"):   cloudflare-api-token   cloudflare-account-id
// Optional environment variables on the job or in JCasC: NOTIFY_EMAIL (pipeline alerts) and CONTACT_EMAIL (public website mailbox)

def SITE_URL = [
  dev       : 'https://dev.kazihealthtechnologies.com',
  staging   : 'https://staging.kazihealthtechnologies.com',
  production: 'https://kazihealthtechnologies.com',
]
def PAGES_PROJECT = [
  dev       : 'kazi-health-dev',
  staging   : 'kazi-health-staging',
  production: 'kazi-health-prod',
]
// Which environments this run should deploy to, from the branch or from the DEPLOY_ENV parameter.
def targetsFor(String branch, String param) {
  if (param && param != 'auto') { return [param] }
  if (branch == 'main') { return ['staging', 'production'] }
  if (branch == 'dev')  { return ['dev'] }
  return []
}

pipeline {
  agent none

  parameters {
    choice(name: 'DEPLOY_ENV', choices: ['auto', 'dev', 'staging', 'production'],
           description: 'auto = decide from the branch. Choose an environment to force a deploy of this branch (production still asks for approval).')
  }

  options {
    timestamps()
    timeout(time: 45, unit: 'MINUTES')
    disableConcurrentBuilds()
    buildDiscarder(logRotator(numToKeepStr: '30', artifactNumToKeepStr: '10'))
  }

  stages {

    stage('Build and test') {
      agent {
        docker {
          image 'mcr.microsoft.com/playwright/python:v1.56.0-noble'
          args  '--ipc=host --init'
          reuseNode true
        }
      }
      environment {
        HOME = "${WORKSPACE}"          // the container user has no home directory
        PW_NO_SANDBOX = '1'            // Chromium runs inside a throwaway container against our own static files
        PYTHONDONTWRITEBYTECODE = '1'
      }
      steps {
        script {
          def targets = targetsFor(env.BRANCH_NAME ?: '', params.DEPLOY_ENV)
          // Test the build that is most like what will ship: the first target, or a dev build for branches that do not deploy.
          def envName = targets ? targets[0] : 'dev'
          withEnv(["KAZI_ENV=${envName}", "SITE_URL=${SITE_URL[envName]}",
                   "BUILD_VERSION=${env.BUILD_NUMBER}-${(env.GIT_COMMIT ?: 'local').take(7)}", "GIT_SHA=${env.GIT_COMMIT ?: ''}"]) {
            sh 'python3 build/build.py'
            sh 'python3 ci/check_site.py dist'
            sh 'python3 ci/browser_checks.py dist'
          }
        }
      }
      post {
        success { archiveArtifacts artifacts: 'dist/**', fingerprint: true, onlyIfSuccessful: true }
      }
    }

    stage('Deploy dev') {
      when { expression { 'dev' in targetsFor(env.BRANCH_NAME ?: '', params.DEPLOY_ENV) } }
      steps { deployTo('dev', SITE_URL, PAGES_PROJECT) }
    }

    stage('Deploy staging') {
      when { expression { 'staging' in targetsFor(env.BRANCH_NAME ?: '', params.DEPLOY_ENV) } }
      steps { deployTo('staging', SITE_URL, PAGES_PROJECT) }
    }

    stage('Approve production') {
      when { expression { 'production' in targetsFor(env.BRANCH_NAME ?: '', params.DEPLOY_ENV) } }
      agent none
      options { timeout(time: 24, unit: 'HOURS') }
      steps {
        input message: "Deploy ${env.GIT_COMMIT?.take(7)} to production (kazihealthtechnologies.com)?",
              ok: 'Deploy to production',
              submitter: 'release-managers'
      }
    }

    stage('Deploy production') {
      when { expression { 'production' in targetsFor(env.BRANCH_NAME ?: '', params.DEPLOY_ENV) } }
      steps { deployTo('production', SITE_URL, PAGES_PROJECT) }
    }
  }

  post {
    failure {
      mail to: (env.NOTIFY_EMAIL ?: 'contact@kazihealth.org'),
           subject: "FAILED: kazi-health-website ${env.BRANCH_NAME} #${env.BUILD_NUMBER}",
           body: "The pipeline failed.\n\n${env.BUILD_URL}console\n"
    }
    fixed {
      mail to: (env.NOTIFY_EMAIL ?: 'contact@kazihealth.org'),
           subject: "Back to normal: kazi-health-website ${env.BRANCH_NAME} #${env.BUILD_NUMBER}",
           body: "${env.BUILD_URL}\n"
    }
  }
}

// Builds for one environment, deploys the folder to its Cloudflare Pages project, then smoke-tests the live host.
def deployTo(String envName, Map siteUrl, Map projects) {
  node {
    checkout scm
    docker.image('mcr.microsoft.com/playwright/python:v1.56.0-noble').inside('--init') {
      withEnv(["HOME=${env.WORKSPACE}", "KAZI_ENV=${envName}", "SITE_URL=${siteUrl[envName]}",
               "BUILD_VERSION=${env.BUILD_NUMBER}-${(env.GIT_COMMIT ?: 'local').take(7)}", "GIT_SHA=${env.GIT_COMMIT ?: ''}"]) {
        sh 'python3 build/build.py'
        sh 'python3 ci/check_site.py dist'
      }
    }
    docker.image('node:22-bookworm-slim').inside('--init') {
      withEnv(["HOME=${env.WORKSPACE}"]) {
        withCredentials([string(credentialsId: 'cloudflare-api-token', variable: 'CLOUDFLARE_API_TOKEN'),
                         string(credentialsId: 'cloudflare-account-id', variable: 'CLOUDFLARE_ACCOUNT_ID')]) {
          sh "ci/deploy.sh '${projects[envName]}' dist '${env.GIT_COMMIT ?: ''}'"
        }
      }
    }
    docker.image('python:3.12-slim').inside('--init') {
      sh "python3 ci/smoke.py '${siteUrl[envName]}' '${envName}' '${env.GIT_COMMIT ?: ''}'"
    }
    deleteDir()
  }
}
