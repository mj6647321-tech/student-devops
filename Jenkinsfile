pipeline {
    agent any
    options { disableConcurrentBuilds(); skipDefaultCheckout() }
    triggers { githubPush() }
  parameters { string(name: 'EMAIL_TO', defaultValue: 'mj6647321@gmail.com', description: 'Recipient email') }
    environment { DB_PASSWORD = credentials('student-db-password') }
    stages {
        stage('Code Linting') {
            steps {
                deleteDir()
                checkout scm
                sh '''mkdir -p reports
                python3 -m venv .venv
                .venv/bin/pip install flake8
                .venv/bin/flake8 app.py tests/test_app.py > reports/lint.txt 2>&1 || { cat reports/lint.txt; exit 1; }
                cat reports/lint.txt
                echo Linting passed'''
            }
        }
        stage('Code Build') {
            steps {
                sh '''.venv/bin/pip install -r requirements.txt
                .venv/bin/python -m compileall app.py
                .venv/bin/python -c "import app"'''
            }
        }
        stage('Containerized Deployment') {
            steps {
                sh '''docker compose -p studentapp build web
                docker compose -p studentapp up -d db web
                docker compose -p studentapp ps
                curl --fail --retry 30 --retry-delay 2 --retry-all-errors http://localhost:5000/'''
            }
        }
        stage('Containerized Selenium Testing') {
            steps {
                sh '''docker compose -p studentapp build tests
                docker compose -p studentapp run --rm --no-deps --user "$(id -u):$(id -g)" -e HOME=/tmp tests'''
            }
        }
    }
    post {
        always {
            script {
                if (!fileExists('reports/report.xml')) {
                    sh 'mkdir -p reports'
                    writeFile file: 'reports/report.xml', text: '<testsuite name="pipeline" tests="2" skipped="2" failures="0" errors="0"><testcase name="test_homepage"><skipped message="Selenium report unavailable"/></testcase><testcase name="test_add_student"><skipped message="Selenium report unavailable"/></testcase></testsuite>'
                }
                archiveArtifacts artifacts: 'reports/*', allowEmptyArchive: true
                junit testResults: 'reports/report.xml'
                if (params.EMAIL_TO?.trim()) {
                    emailext to: params.EMAIL_TO,
                        subject: "${env.JOB_NAME} #${env.BUILD_NUMBER} - ${currentBuild.currentResult}",
                        body: "Build number: ${env.BUILD_NUMBER}\nStatus: ${currentBuild.currentResult}\nBuild URL: ${env.BUILD_URL}\nSee attached report (skipped if tests could not run).",
                        attachmentsPattern: 'reports/report.xml'
                } else { echo 'Set EMAIL_TO to enable email notification' }
            }
        }
    }
}
