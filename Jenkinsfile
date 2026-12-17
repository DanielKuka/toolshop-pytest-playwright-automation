pipeline {
  agent { dockerfile true }

  parameters {
    choice(name: 'MARKER', choices: ['smoke', 'api', 'ui', 'regression', 'all'], description: 'Which tests to run')
    string(name: 'WORKERS', defaultValue: '4', description: 'pytest-xdist workers')
  }

  options { timeout(time: 20, unit: 'MINUTES'); timestamps() }

  stages {
    stage('Test') {
      steps {
        script {
          def selector = params.MARKER == 'all' ? '' : "-m ${params.MARKER}"
          sh "pytest -n ${params.WORKERS} ${selector} --reruns 1 --reruns-delay 2"
        }
      }
    }
  }

  post {
    always {
      allure includeProperties: false, results: [[path: 'allure-results']]   // needs the Jenkins Allure plugin
      archiveArtifacts artifacts: 'test-results/**', allowEmptyArchive: true  // traces + screenshots of failures
    }
  }
}
