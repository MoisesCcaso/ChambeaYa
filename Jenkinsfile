pipeline {
  agent any
  // un build a la vez: staging y servidor usan puertos fijos
  options { timestamps(); disableConcurrentBuilds() }
  triggers { githubPush() }
  environment {
    POETRY_VIRTUALENVS_IN_PROJECT = 'true'
    // API REST y cliente (vistas) en procesos y puertos distintos.
    // Produccion usa los mismos puertos que el entorno local (.env): API 5000, cliente 5001.
    APP_PORT = '5000'
    APP_CLIENT_PORT = '5001'
    STAGING_PORT = '5002'
    STAGING_CLIENT_PORT = '5003'
  }
  stages {
    stage('Build (Poetry)') {
      steps {
        // Poetry dentro del workspace: misma version que poetry.lock, sin instalar nada para el usuario jenkins
        sh '''
          python3 -m venv .poetry-venv
          .poetry-venv/bin/pip install -q "poetry==2.4.3"
          .poetry-venv/bin/poetry install --no-interaction
          .poetry-venv/bin/poetry build
        '''
      }
      post { success { archiveArtifacts artifacts: 'dist/*', fingerprint: true } }
    }
    stage('Pruebas unitarias (pytest)') {
      steps {
        // las funcionales (Selenium) corren despues, contra el staging
        sh '.poetry-venv/bin/poetry run pytest --ignore=src/test/functional --junitxml=reports/junit.xml --cov --cov-report=xml'
      }
      post { always { junit 'reports/junit.xml' } }
    }
    stage('Analisis SonarQube') {
      steps {
        script {
          def scanner = tool 'sonar-scanner'
          withSonarQubeEnv('SonarQube') { sh "${scanner}/bin/sonar-scanner" }
        }
      }
    }
    stage('Quality Gate') {
      steps { timeout(time: 5, unit: 'MINUTES') { waitForQualityGate abortPipeline: true } }
    }
    stage('Staging efimero') {
      // instancia desechable con BD nueva dentro del workspace: las pruebas no tocan el servidor real
      steps { sh 'sh scripts/ci/deploy.sh "$WORKSPACE/.staging" "$STAGING_PORT" "$STAGING_CLIENT_PORT"' }
    }
    stage('Pruebas de rendimiento (JMeter)') {
      steps {
        timeout(time: 10, unit: 'MINUTES') {
          sh '''
            set -eu
            mkdir -p reports
            rm -f reports/jmeter.jtl
            rm -rf reports/jmeter-html

            if [ -z "${JMETER_HOME:-}" ]; then
              echo "Configura JMETER_HOME en el agente Jenkins con la raíz de Apache JMeter" >&2
              exit 1
            fi
            jmeter_bin="$JMETER_HOME/bin/jmeter"
            if [ ! -x "$jmeter_bin" ]; then
              echo "No se encontró un ejecutable en $jmeter_bin" >&2
              exit 1
            fi
            "$jmeter_bin" --version

            plan="$WORKSPACE/.jmeter-ci.jmx"
            trap 'rm -f "$plan"' EXIT
            python3 scripts/ci/prepare_jmeter_plan.py \\
              "performance/ChambeaYa - Pruebas de rendimiento.jmx" "$plan"

            "$jmeter_bin" -n -t "$plan" \\
              -JAPI_HOST=127.0.0.1 \\
              -JAPI_PORT="$STAGING_PORT" \\
              -JDEMO_PASSWORD=Demo1234 \\
              -Jjmeter.save.saveservice.output_format=csv \\
              -Jjmeter.save.saveservice.print_field_names=true \\
              -Jjmeter.save.saveservice.successful=true \\
              -l reports/jmeter.jtl -e -o reports/jmeter-html

            python3 scripts/ci/check_jmeter_results.py reports/jmeter.jtl
          '''
        }
      }
      post {
        always {
          archiveArtifacts artifacts: 'reports/jmeter.jtl,reports/jmeter-html/**', allowEmptyArchive: true
        }
      }
    }
    stage('Pruebas funcionales (Selenium)') {
      steps {
        sh '''
          CHAMBEAYA_BASE_URL="http://127.0.0.1:$STAGING_CLIENT_PORT" CHAMBEAYA_API_URL="http://127.0.0.1:$STAGING_PORT" \
            .poetry-venv/bin/poetry run pytest src/test/functional \
            --junitxml=reports/functional.xml --html=reports/functional.html --self-contained-html
        '''
      }
      post {
        always {
          junit 'reports/functional.xml'
          archiveArtifacts artifacts: 'reports/functional.html', allowEmptyArchive: true
        }
      }
    }
    stage('Pruebas de API (Postman/Newman)') {
      // escenarios BDD de postman/ contra la API de staging; mismo UID que jenkins para poder limpiar reports/
      steps {
        sh '''
          mkdir -p reports
          rm -f reports/newman.xml
          docker run --rm --network host --user "$(id -u):$(id -g)" \\
            -v "$WORKSPACE:/etc/newman" postman/newman:6-alpine \\
            run postman/ChambeaYa.postman_collection.json \\
            -e postman/ChambeaYa.postman_environment.json \\
            --env-var base_url="http://127.0.0.1:$STAGING_PORT" \\
            --reporters cli,junit --reporter-junit-export reports/newman.xml
        '''
      }
      post { always { junit allowEmptyResults: true, testResults: 'reports/newman.xml' } }
    }
    stage('OWASP ZAP Client y API Scan') {
      steps {
        sh '''
          mkdir -p reports
          # El contenedor ZAP corre como UID 1000, distinto al usuario jenkins.
          # reports/ es temporal del build y se monta en /zap/wrk para generar los artefactos.
          chmod 0777 reports
          rm -f reports/zap-client.html reports/zap-client.json reports/zap-api.html reports/zap-api.json
          set +e
          docker run --no-healthcheck --rm --network host \\
            -v "$WORKSPACE/reports:/zap/wrk/:rw" \\
            ghcr.io/zaproxy/zaproxy:stable zap-baseline.py \\
            -t "http://127.0.0.1:$STAGING_CLIENT_PORT" -m 1 \\
            -d -r zap-client.html -J zap-client.json
          client_status=$?
          docker run --no-healthcheck --rm --network host \\
            -v "$WORKSPACE/reports:/zap/wrk/:rw" \\
            ghcr.io/zaproxy/zaproxy:stable zap-api-scan.py \\
            -t "http://127.0.0.1:$STAGING_PORT/openapi.json" -f openapi \\
            -z "-config scanner.maxScanDurationInMins=5 -config scanner.maxRuleDurationInMins=1" \\
            -d -r zap-api.html -J zap-api.json
          api_status=$?
          set -e

          # Los scans empaquetados devuelven 1/2 por FAIL/WARN; 3 indica un error.
          if [ "$client_status" -gt 2 ] || [ "$api_status" -gt 2 ]; then
            echo "ZAP no pudo completar uno o más escaneos" >&2
            exit 1
          fi
          python3 scripts/ci/check_zap_reports.py reports/zap-client.json reports/zap-api.json
        '''
      }
      post { always { archiveArtifacts artifacts: 'reports/zap-client.html,reports/zap-client.json,reports/zap-api.html,reports/zap-api.json', allowEmptyArchive: true } }
    }
    stage('Despliegue') {
      // solo se llega aqui si todo lo anterior paso; construye imagen Docker y despliega contenedores con rollback
      steps {
        script {
          def imageName = env.DOCKER_REPO?.trim() ? env.DOCKER_REPO.trim() : 'chambeaya'
          sh "sh scripts/ci/deploy_docker.sh \"\$JENKINS_HOME/chambeaya\" \"\$APP_PORT\" \"\$APP_CLIENT_PORT\" \"build-\${BUILD_NUMBER}\" '${imageName}'"
        }
      }
    }
    stage('Publicar imagen (Docker Hub)') {
      // se ejecuta solo si DOCKER_REPO esta configurado en Jenkins (ej. usuario/chambeaya) junto a la credencial dockerhub-creds
      when {
        expression { return (env.DOCKER_REPO?.trim() ?: '') != '' }
      }
      steps {
        script {
          def imageName = env.DOCKER_REPO.trim()
          def imageTag = "build-${env.BUILD_NUMBER}"
          withCredentials([usernamePassword(
            credentialsId: 'dockerhub-creds',
            usernameVariable: 'DOCKER_USER',
            passwordVariable: 'DOCKER_PASS'
          )]) {
            sh """
              set -eu
              echo "\$DOCKER_PASS" | docker login -u "\$DOCKER_USER" --password-stdin
              docker push '${imageName}:${imageTag}'
              docker push '${imageName}:latest'
              docker logout
            """
          }
        }
      }
    }
  }
  post {
    always {
      sh 'for f in app client; do if [ -f "$WORKSPACE/.staging/$f.pid" ]; then kill "$(cat "$WORKSPACE/.staging/$f.pid")" 2>/dev/null || true; fi; done'
      cleanWs()
    }
  }
}
