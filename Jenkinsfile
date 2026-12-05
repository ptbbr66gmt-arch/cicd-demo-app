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
                script {
                    env.GIT_COMMIT_SHA = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
                    env.SHORT_SHA = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    env.GIT_BRANCH_NAME = params.GIT_BRANCH
                }
                sh '''
                    echo "=== Checkout Info ==="
                    echo "SHA: ${GIT_COMMIT_SHA}"
                    echo "Short SHA: ${SHORT_SHA}"
                    echo "Branch: ${GIT_BRANCH_NAME}"
                    echo "Build Number: ${BUILD_NUMBER}"
                '''
            }
        }

        stage('Validate') {
            steps {
                script {
                    def required = ['Dockerfile', 'Jenkinsfile', 'ansible/deploy.yml', 'requirements.txt', 'src/calculator.py']
                    required.each { file ->
                        if (!fileExists(file)) {
                            error("Обязательный файл отсутствует: ${file}")
                        }
                    }

                    if (!params.REPO_URL?.trim()) {
                        error("REPO_URL не может быть пустым")
                    }
                    if (!params.GIT_BRANCH?.trim()) {
                        error("GIT_BRANCH не может быть пустым")
                    }

                    def port = params.APP_PORT as Integer
                    if (port < 1024 || port > 65535) {
                        error("APP_PORT должен быть целым числом от 1024 до 65535")
                    }

                    if (params.DEPLOY && !params.RUN_TESTS) {
                        error("Нельзя выполнять DEPLOY=true при RUN_TESTS=false")
                    }
                }
            }
        }

       stage('Lint') {
            steps {
                sh '''
                    python3 -m pip install --break-system-packages -r requirements.txt flake8
                    python3 -m flake8 src tests
                '''
            }
        }

        stage('Test') {
            when {
                expression { return params.RUN_TESTS }
            }
            steps {
                sh '''
                    python3 -m pip install --break-system-packages -r requirements.txt coverage
                    python3 -m coverage run -m unittest discover -s tests -v
                    python3 -m coverage xml -o coverage.xml
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: 'coverage.xml', allowEmptyArchive: true
                }
            }
        }
        stage('Build Image') {
            steps {
                script {
                    env.IMAGE_NAME = "student-app:${BUILD_NUMBER}-${env.SHORT_SHA}"
                }
                sh '''
                    echo "Building image: ${IMAGE_NAME}"
                    docker build -t ${IMAGE_NAME} .
                    
                    # Создаём build-info.txt
                    cat > build-info.txt << EOL
SHA: ${GIT_COMMIT_SHA}
Branch: ${GIT_BRANCH_NAME}
Build Number: ${BUILD_NUMBER}
Image: ${IMAGE_NAME}
EOL
                    cat build-info.txt
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: 'build-info.txt', allowEmptyArchive: true
                }
            }
        }

        stage('Deploy') {
            when {
                expression { return params.DEPLOY }
            }
            steps {
                sh '''
                    ansible-playbook ansible/deploy.yml \
                      -e "image_name=${IMAGE_NAME}" \
                      -e "app_port=${APP_PORT}"
                '''
            }
        }
    stage('Verify') {
            when {
                expression { return params.DEPLOY }
            }
            steps {
                sh '''
                    echo "Проверяем http://127.0.0.1:${APP_PORT}/health"
                    RESPONSE=$(curl --fail --retry 5 --retry-delay 2 http://127.0.0.1:${APP_PORT}/health)
                    echo "$RESPONSE"
                    echo "$RESPONSE" | grep -q "ok"
                '''
            }
        }
    }
    post {
        always {
            script {
                echo "=== Pipeline finished with status: ${currentBuild.currentResult} ==="
            }
        }
        success {
            echo "SUCCESS"
        }
        failure {
            echo "FAILURE — смотрите логи выше"
        }
    }
}
