pipeline {
  agent { label 'predictedu-linux' }
  options { skipDefaultCheckout(true); disableConcurrentBuilds(); timeout(time: 45, unit: 'MINUTES') }
  triggers { githubPush() }
  parameters { booleanParam(name: 'ACADEMY_APPROVED', defaultValue: false, description: 'Crédits ECR et déploiement autorisés pour cette session uniquement') }
  environment { AWS_REGION = 'us-east-1'; AWS_PAGER = ''; VITE_API_URL = '/api' }
  stages {
    stage('Checkout') {
      steps {
        checkout scm
        script { env.RELEASE = sh(script: 'git rev-parse HEAD', returnStdout: true).trim() }
      }
    }
    stage('Build') {
      steps {
        sh '''
          set -eu
          python3 -m venv .ci-venv
          .ci-venv/bin/pip install -r requirements-api.txt pytest httpx
          .ci-venv/bin/python -m compileall -q src
          npm --prefix frontend ci --ignore-scripts
          npm --prefix frontend run build
        '''
      }
    }
    stage('Tests') {
      steps {
        sh '''
          set -eu
          .ci-venv/bin/python -m scripts.check_api
          test -n "$PFA_FIXTURES" && test -d "$PFA_FIXTURES"
          suite=$(mktemp -d)
          cp -R src tests "$suite/"
          mkdir -p "$suite/data/raw" "$suite/models"
          cp "$PFA_FIXTURES"/*.xlsx "$suite/data/raw/"
          py="$PWD/.ci-venv/bin/python"
          report="$PWD/results.xml"
          cd "$suite"
          "$py" -m pytest tests/test_ml.py --junitxml="$report"
        '''
      }
      post { always { junit allowEmptyResults: true, testResults: 'results.xml' } }
    }
    stage('SonarQube') {
      steps { withSonarQubeEnv('sonar-pfa') { sh 'sonar-scanner' } }
    }
    stage('Quality Gate') {
      steps { timeout(time: 5, unit: 'MINUTES') { waitForQualityGate abortPipeline: true } }
    }
    stage('Docker') {
      steps {
        sh '''
          set -eu
          docker build -t "pfa-api:$RELEASE" .
          docker build -t "pfa-web:$RELEASE" frontend
        '''
      }
    }
    stage('Trivy') {
      steps {
        sh '''
          set -eu
          for component in api web; do
            trivy image --scanners vuln,secret --severity HIGH,CRITICAL --exit-code 1 "pfa-$component:$RELEASE"
          done
        '''
      }
    }
    stage('Publication ECR') {
      when { allOf { branch 'devops/industrialisation-aws'; expression { params.ACADEMY_APPROVED } } }
      steps { sh 'bash scripts/academy/push.sh "$RELEASE"' }
    }
    stage('K3s, test HTTP et rollback') {
      when { allOf { branch 'devops/industrialisation-aws'; expression { params.ACADEMY_APPROVED } } }
      steps { sh 'bash scripts/academy/deploy.sh "$RELEASE"' }
    }
  }
}
