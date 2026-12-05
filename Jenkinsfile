pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL', defaultValue: 'https://github.com/ptbbr66gmt-arch/cicd-demo-app.git', description: 'HTTPS URL of the repository')
        string(name: 'GIT_BRANCH', defaultValue: 'master', description: 'Branch to build')
        booleanParam(name: 'RUN_TESTS', defaultValue: true, description: 'Run unit tests')
        booleanParam(name: 'DEPLOY', defaultValue: false, description: 'Allow local deploy')
        string(name: 'APP_PORT', defaultValue: '18080', description: 'Host port for the application')
    }

    environment {
        IMAGE_NAME = ''
        SHORT_SHA = ''
    }

    stages {
        stage('Checkout') {
            steps {
                deleteDir()
                checkout([
                    $class: 'GitSCM',
                    branches: [[name: "*/${params.GIT_BRANCH}"]],
                    userRemoteConfigs: [[url: params.REPO_URL]]
                ])
                script {
                    env.GIT_COMMIT_SHA = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
                    env.SHORT_SHA = env.GIT_COMMIT_SHA.take(7)
                    echo "Branch: ${params.GIT_BRANCH}"
                    echo "Commit SHA: ${env.GIT_COMMIT_SHA}"
                    echo "BUILD_NUMBER: ${env.BUILD_NUMBER}"
                }
            }
        }

        stage('Validate') {
            steps {
                script {
                    // Обязательные файлы
                    def required = ['README.md', 'requirements.txt', 'src', 'tests', 'Dockerfile', 'Jenkinsfile', 'ansible/deploy.yml']
                    required.each { item ->
                        if (!fileExists(item)) {
                            error "Missing required file or directory: ${item}"
                        }
                    }

                    // Параметры
                    if (!params.REPO_URL?.trim()) {
                        error "REPO_URL is empty"
                    }
                    if (!params.GIT_BRANCH?.trim()) {
                        error "GIT_BRANCH is empty"
                    }

                    // Порт
                    def port = params.APP_PORT as Integer
                    if (port < 1024 || port > 65535) {
                        error "APP_PORT must be an integer between 1024 and 65535 (got ${params.APP_PORT})"
                    }

                    // Запрет деплоя без тестов
                    if (params.DEPLOY == true && params.RUN_TESTS == false) {
                        error "DEPLOY=true is not allowed when RUN_TESTS=false. Pipeline aborted before deployment."
                    }

                    echo "Validation passed"
                }
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    python3 -m pip install --user -r requirements.txt
                    python3 -m flake8 src tests --max-line-length=120
                '''
            }
        }

        stage('Test') {
            when {
                expression { return params.RUN_TESTS == true }
            }
            steps {
                sh '''
                    python3 -m coverage run -m unittest discover -s tests -v
                    python3 -m coverage xml -o coverage.xml
                '''
            }
        }

        stage('Build Image') {
            steps {
                script {
                    env.IMAGE_NAME = "student-app:${env.BUILD_NUMBER}-${env.SHORT_SHA}"
                    sh """
                        docker build -t ${env.IMAGE_NAME} .
                        echo "Built image: ${env.IMAGE_NAME}"
                    """

                    // build-info.txt
                    sh """
                        echo "Build number: ${env.BUILD_NUMBER}" > build-info.txt
                        echo "Commit SHA: ${env.GIT_COMMIT_SHA}" >> build-info.txt
                        echo "Branch: ${params.GIT_BRANCH}" >> build-info.txt
                        echo "Image: ${env.IMAGE_NAME}" >> build-info.txt
                    """
                }
            }
        }

        stage('Deploy') {
            when {
                expression { return params.DEPLOY == true }
            }
            steps {
                sh """
                    ansible-playbook ansible/deploy.yml \
                        -e image_name=${env.IMAGE_NAME} \
                        -e app_port=${params.APP_PORT}
                """
            }
        }

        stage('Verify') {
            when {
                expression { return params.DEPLOY == true }
            }
            steps {
                sh """
                    curl --fail --retry 5 --retry-delay 3 \
                         http://127.0.0.1:${params.APP_PORT}/health
                """
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'build-info.txt, coverage.xml', allowEmptyArchive: true
            echo "Pipeline finished. Status: ${currentBuild.currentResult}"
        }
        success {
            echo "Pipeline completed SUCCESSFULLY"
        }
        failure {
            echo "Pipeline FAILED"
        }
    }
}
