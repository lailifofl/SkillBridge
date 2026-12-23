# SkillBridge

**SkillBridge** is a web-based platform designed to help users identify skill gaps and explore job opportunities in Indonesia.

The platform connects job seekers with companies and provides information about job vacancies, skill requirements, and training opportunities. It also helps job seekers evaluate their skills against the requirements of available job vacancies.

## Features

### Job Seeker
- Register, log in, and manage account information.
- Manage personal profile and work experience.
- Add, update, and delete skills.
- Upload CV and profile photo.
- Search and filter job vacancies.
- View job details and skill match percentage.
- Apply for job vacancies.
- Track application status and view notifications.
- Explore training and development programs.

### Company
- Manage company profile.
- Create, view, update, and delete job vacancies.
- View applicants and their details.
- Update application status.

## Technologies Used

| Component | Technology |
|---|---|
| Programming Language | Python |
| Web Framework | Django |
| Database | PostgreSQL |
| Frontend | HTML and CSS |
| Version Control | Git and GitHub |

## Database

SkillBridge uses PostgreSQL as its relational database management system.

The database consists of **18 main application tables**:

1. users
2. job_seekers
3. companies
4. provinces
5. cities
6. skills
7. job_seeker_skills
8. work_experiences
9. job_vacancies
10. job_requirements
11. applications
12. notifications
13. training_providers
14. training_programs
15. training_skills
16. enrollments
17. certificates
18. unemployment_statistics

These tables support user management, job seeker profiles, company information, skill management, job vacancies, applications, training programs, and unemployment statistics.

## Project Structure

```text
SkillBridge/
├── config/
├── core/
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

Follow the instructions below to run SkillBridge on your local machine.

### 1. Clone the Repository

```bash
git clone https://github.com/lailifofl/SkillBridge.git
cd SkillBridge
```

### 2. Create a Virtual Environment

This project uses Python 3.12.

Using Conda:

```bash
conda create -n skillbridge python=3.12
conda activate skillbridge
```

### 3. Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Configure the required environment variables according to your local PostgreSQL configuration:

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=your-database-name
DB_USER=your-database-user
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=5432
```

Replace the example values with your actual local configuration.

**Important:** Do not upload your actual `.env` file or database credentials to GitHub.

### 5. Configure PostgreSQL Database

Make sure PostgreSQL is installed and running on your computer.

Create a new database using PostgreSQL:

```sql
CREATE DATABASE skillbridge;
```

Download the database backup file `skillbridge_backup_compatible.sql` from the project repository.

Import the database backup using:

```bash
psql -U your-database-user -d skillbridge -f skillbridge_backup_compatible.sql
```

Make sure the database name and credentials match the configuration in your `.env` file.

### 6. Run Database Migrations

After configuring the database, run:

```bash
python manage.py migrate
```

### 7. Run the Development Server

Start the Django development server:

```bash
python manage.py runserver
```

Open your browser and access:

```text
http://127.0.0.1:8000/
```

The SkillBridge application should now be accessible locally.

## Live Demo

The deployed version of SkillBridge can be accessed through the following link:

**Website:** https://skillbridge-850n.ethiodeploy.app/

## Video Demonstration

The project demonstration video shows the main features and functionality of the SkillBridge application.

**Video Link:** https://drive.google.com/drive/folders/1LGOrdwTSv2juBm8K5iHEEo5LDE5HrwTj?usp=sharing

Make sure the video sharing permission is set to allow access to anyone with the link.

## Project Repository

GitHub Repository:

https://github.com/lailifofl/SkillBridge

## Project Description

SkillBridge was developed as part of the Database Technology Final Project at BINUS University.

The project demonstrates the implementation of a database-driven web application using Django and PostgreSQL. It focuses on relational database design, data management operations (CRUD), and the integration of database functionality into a web-based application.
