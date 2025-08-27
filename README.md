# End‑to‑End DevOps Project: Git → GitHub → Docker/Docker Hub → SonarQube → Trivy → Jenkins → AWS (EC2)

A minimal but production‑style CI/CD pipeline for a Python Flask API, built with:
- **Git & GitHub** for version control
- **Docker** to containerize
- **Docker Hub** as registry
- **SonarQube** for code quality & coverage
- **Trivy** for image vulnerability scanning
- **Jenkins** for CI/CD orchestration
- **AWS EC2** for deployment (pull from Docker Hub)

---

## Architecture (high level)

```text
Dev → Git commit → GitHub webhook → Jenkins Pipeline
                                     ├── Test (pytest) + Coverage
                                     ├── SonarQube Analysis + Quality Gate
                                     ├── Build Docker image
                                     ├── Trivy scan (fail on HIGH/CRITICAL)
                                     ├── Push image to Docker Hub
                                     └── Deploy to AWS EC2 via SSH (pull, restart)
EC2 (Docker) ← pulls image from Docker Hub and runs container behind port 80
```

---

## 1) Prerequisites

- A GitHub repository (private or public).
- Docker installed on the Jenkins agent (and permission to use the Docker socket).
- A running **SonarQube** server (e.g. `docker run -d --name sonarqube -p 9000:9000 sonarqube:lts-community`), then create a token.
- **Jenkins plugins**: Pipeline, Blue Ocean (optional), SonarQube Scanner for Jenkins, Credentials Binding, SSH Agent.
- A **Docker Hub** account/repository.
- An **AWS EC2** instance (Amazon Linux 2023 or Ubuntu LTS), with security group open on **80** (and **22** for SSH). Attach a key‑pair.
- Jenkins Credentials:
    - `dockerhub-creds` (Username/Password for Docker Hub)
    - `sonar-token` (Secret Text from SonarQube)
    - `aws-ec2-ssh` (SSH private key for your EC2)
- Jenkins Global Env (or Pipeline params):
    - `SONAR_HOST_URL` (e.g. `http://<jenkins-host>:9000` or your Sonar URL)

---

## 2) Project layout

```text
app/                 # Flask app
tests/               # Pytest unit tests
Dockerfile           # Build container
sonar-project.properties
Jenkinsfile          # CI/CD pipeline
deploy/
  remote_deploy.sh   # Pull & restart container on EC2
  setup_ec2.sh       # One-time EC2 Docker install (run on the server)
```

---

## 3) One‑time: prepare EC2

SSH into the EC2 and run:
```bash
# Amazon Linux 2023
curl -fsSL https://raw.githubusercontent.com/ | true
# Use the provided script instead:
bash deploy/setup_ec2.sh
```

This installs Docker, adds your user to the `docker` group, enables the service, and opens nothing else (security is SG‑based).

---

## 4) Local test (optional)

```bash
# Build and run locally
docker build -t local/flask-api:dev .
docker run -d --rm -p 8080:5000 --name flask-api local/flask-api:dev
curl http://localhost:8080/healthz
curl 'http://localhost:8080/v1/greet?name=William'
```

---

## 5) Jenkins Pipeline

- Create a **Multibranch** (or simple) Pipeline pointing to your GitHub repo.
- Ensure credentials & `SONAR_HOST_URL` env are configured.
- First run will compile, test, scan, build, push, then deploy to EC2.

> **Tags & repo** are parameterized; set `DOCKERHUB_REPO` as `yourdockerhub/flask-api` (e.g. `williamfoma/flask-api`).

---

## 6) SonarQube notes

- Log into SonarQube (`admin`/`admin` initially) → create a **Project** matching `sonar.projectKey` in `sonar-project.properties`.
- Create a token (User → My Account → Security) and store it in Jenkins as `sonar-token` (Secret Text).
- Optionally configure **webhook** back to Jenkins for Quality Gate waiting at: `http://<jenkins>/sonarqube-webhook/`.

---

## 7) Trivy notes

The pipeline uses the official Trivy container to scan the local image and fails the build if **HIGH/CRITICAL** vulnerabilities are found.

---

## 8) Deploy flow

Jenkins connects to EC2 via SSH, uploads `deploy/remote_deploy.sh`, and runs it:
- Pulls the new image from Docker Hub
- Replaces any running container
- Exposes service on port **80**

---

## Useful Commands

```bash
# Run tests with coverage locally
python -m pip install -r app/requirements.txt -r requirements-dev.txt
pytest --cov=app --cov-report=xml

# Build & scan image locally
docker build -t yourdockerhub/flask-api:test .
docker run -it --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:latest image yourdockerhub/flask-api:test

# Push image manually
docker login
docker push yourdockerhub/flask-api:test
```

---

## Next steps / ideas
- Replace EC2 with **ECS Fargate** or **EKS** (Kubernetes) using Terraform or AWS Copilot.
- Add a **staging** environment and manual approval in Jenkins.
- Add **Nginx** as a reverse proxy with HTTPS (ACM + ALB or Nginx + Certbot).
