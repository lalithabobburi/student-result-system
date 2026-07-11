# System Diagrams

## 1. System Architecture

```mermaid
graph TD
    A[Browser - HTML/CSS/JS] -->|HTTP| B[Flask Application]
    B -->|SQLAlchemy ORM| C[(MySQL Database)]
    B -->|/metrics| D[Prometheus]
    D -->|Query API| E[Grafana Dashboard]
    B -->|Session Cookie| A
    F[Docker Compose / Kubernetes] -.orchestrates.-> B
    F -.orchestrates.-> C
    F -.orchestrates.-> D
    F -.orchestrates.-> E
```

## 2. Application Flowchart (Login → View Results)

```mermaid
flowchart TD
    Start([Student opens app]) --> Login{Has account?}
    Login -- No --> Register[Register new account]
    Register --> LoginPage[Go to Login Page]
    Login -- Yes --> LoginPage
    LoginPage --> Submit[Submit credentials]
    Submit --> Verify{Password valid?}
    Verify -- No --> Fail[Show error, log failure metric]
    Fail --> LoginPage
    Verify -- Yes --> Session[Create session, log success metric]
    Session --> Dashboard[Show Dashboard]
    Dashboard --> ViewResults[Open Results Page]
    ViewResults --> SelectSemester[Select semester / search subject]
    SelectSemester --> Fetch[Call /api/results/search]
    Fetch --> Display[Render subject grades + SGPA]
    Display --> End([Done])
```

## 3. Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o| STUDENTS : "has profile"
    STUDENTS ||--o{ RESULTS : "has"
    SEMESTERS ||--o{ SUBJECTS : "offers"
    SEMESTERS ||--o{ RESULTS : "recorded in"
    SUBJECTS ||--o{ RESULTS : "graded in"
    USERS ||--o{ LOGIN_LOGS : "attempts"

    USERS {
        int id PK
        string username
        string email
        string password_hash
        string role
    }
    STUDENTS {
        int id PK
        int user_id FK
        string roll_number
        string full_name
        string department
        int batch_year
    }
    SEMESTERS {
        int id PK
        int semester_number
        string semester_name
    }
    SUBJECTS {
        int id PK
        int semester_id FK
        string subject_code
        string subject_name
        int credits
    }
    RESULTS {
        int id PK
        int student_id FK
        int semester_id FK
        int subject_id FK
        string grade
        decimal grade_point
    }
    LOGIN_LOGS {
        int id PK
        int user_id FK
        string status
        datetime timestamp
    }
```

## 4. Deployment Diagram (Kubernetes)

```mermaid
graph TB
    subgraph Cluster["Kubernetes Cluster (Minikube)"]
        subgraph BackendDeploy["Deployment: student-result-backend (2-6 replicas)"]
            P1[Pod: backend-1]
            P2[Pod: backend-2]
            P3[Pod: backend-N...]
        end
        SVC[Service: student-result-backend-service - NodePort 30080]
        HPA[HorizontalPodAutoscaler - CPU target 60%]
        CM[ConfigMap: srms-backend-config]
        SEC[Secret: srms-backend-secret]
        MYSQLDEP[Deployment: srms-mysql]
        MYSQLSVC[Service: srms-mysql-service]
        PVC[PersistentVolumeClaim: srms-mysql-pvc]

        SVC --> P1
        SVC --> P2
        SVC --> P3
        HPA -.monitors & scales.-> BackendDeploy
        CM -.injects config.-> P1
        SEC -.injects secrets.-> P1
        P1 -->|3306| MYSQLSVC
        MYSQLSVC --> MYSQLDEP
        MYSQLDEP --> PVC
    end

    User([Student's Browser]) -->|NodePort 30080| SVC
    Prom[Prometheus - external/compose] -->|scrapes /metrics| P1
    Prom -->|scrapes /metrics| P2
```
