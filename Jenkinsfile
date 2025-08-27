pipeline {
  agent any

  options {
    timestamps()
    ansiColor('xterm')
  }

  parameters {
    string(name: 'DOCKERHUB_REPO', defaultValue: 'yourdockerhub/flask-api', description: 'Docker Hub repo (e.g., williamfoma/flask-api)')
    string(name: 'IMAGE_TAG', defaultValue: "build-${env.BUILD_NUMBER}", description: 'Image tag to use')
    string(name: 'EC2_HOST', defaultValue: 'ec2-xx-xx-xx-xx.compute-1.amazonaws.com', description: 'Public DNS or IP of your EC2 instance')
    string(name: 'EC2_USER', defaultValue: 'ec2-user', description: 'SSH user (ec2-user for Amazon Linux, ubuntu for Ubuntu)')
    booleanParam(name: 'DEPLOY', defaultValue: true, description: 'Deploy to EC2 after push?')
  }

  environment {
    IMAGE = "${params.DOCKERHUB_REPO}:${params.IMAGE_TAG}"
    SONAR_HOST_URL = credentials('SONAR_HOST_URL') // Alternatively set as Global env; or remove this and use env var on master
  }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }

    stage('Unit Tests & Coverage') {
      steps {
        sh '''
          docker run --rm -v "$PWD":/ws -w /ws python:3.11 bash -lc "
            pip install --no-cache-dir -r app/requirements.txt -r requirements-dev.txt &&
            pytest --cov=app --cov-report=xml
          "
        '''
      }
      post {
        always {
          junit allowEmptyResults: true, testResults: '**/junit*.xml'
          recordCoverage tools: [[parser: 'COBERTURA', pattern: 'coverage.xml']], sourceCodeRetention: 'NEVER'
        }
      }
    }

    stage('SonarQube Analysis') {
      environment {
        SONAR_TOKEN = credentials('sonar-token')
      }
      steps {
        // Use sonar-scanner in Docker to avoid installing on agent
        sh '''
          docker run --rm                 -e SONAR_HOST_URL="${SONAR_HOST_URL:-$SONAR_HOST_URL}"                 -e SONAR_LOGIN="$SONAR_TOKEN"                 -v "$PWD":/usr/src sonarsource/sonar-scanner-cli:latest
        '''
      }
    }

    stage('Build Docker Image') {
      steps {
        sh 'docker build -t "$IMAGE" .'
      }
    }

    stage('Trivy Scan') {
      steps {
        sh '''
          docker run --rm                 -v /var/run/docker.sock:/var/run/docker.sock                 aquasec/trivy:latest image --exit-code 1 --severity HIGH,CRITICAL "$IMAGE"
        '''
      }
    }

    stage('Push to Docker Hub') {
      environment {
        DOCKERHUB = credentials('dockerhub-creds')
      }
      steps {
        sh '''
          echo "$DOCKERHUB_PSW" | docker login -u "$DOCKERHUB_USR" --password-stdin
          docker push "$IMAGE"
        '''
      }
    }

    stage('Deploy to EC2') {
      when { expression { return params.DEPLOY } }
      environment {
        SSH_KEY = credentials('aws-ec2-ssh')
      }
      steps {
        sh '''
          # Copy deploy script and execute remotely
          chmod +x deploy/remote_deploy.sh
          scp -o StrictHostKeyChecking=no -i "$SSH_KEY" deploy/remote_deploy.sh ${EC2_USER}@${EC2_HOST}:/tmp/remote_deploy.sh
          ssh -o StrictHostKeyChecking=no -i "$SSH_KEY" ${EC2_USER}@${EC2_HOST} "bash /tmp/remote_deploy.sh '$IMAGE'"
        '''
      }
    }
  }

  post {
    success {
      echo "✅ Pipeline complete. Deployed ${IMAGE}"
    }
    failure {
      echo "❌ Pipeline failed. Check logs above."
    }
  }
}
