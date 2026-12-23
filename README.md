# SkillBridge

**SkillBridge** is a web-based platform designed to help users identify skill gaps and explore job opportunities in Indonesia.

The platform connects job seekers with companies and provides information about job vacancies, skill requirements, and training opportunities.

## Features

### Job Seeker
- Register, login, and manage account information.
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

- **Programming Language:** Python
- **Web Framework:** Django
- **Database:** PostgreSQL
- **Frontend:** HTML and CSS
- **Version Control:** Git and GitHub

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

### 1. Clone the Repository

```bash
git clone https://github.com/lailifofl/SkillBridge.git
cd SkillBridge
```

### 2. Create a Virtual Environment

Using Conda:

```bash
conda create -n skillbridge python=3.12
conda activate skillbridge
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory and configure the required environment variables.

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

Do not upload your actual `.env` file or database credentials to GitHub.

### 5. Configure PostgreSQL

Make sure PostgreSQL is installed and running.

Create the project database and import the SkillBridge database backup before running the application.

### 6. Run the Development Server

```bash
python manage.py runserver
```

Open the following address in your browser:

```text
http://127.0.0.1:8000/
```

## Database

SkillBridge uses PostgreSQL as its relational database management system.

The database contains 18 main application tables covering user accounts, job seeker profiles, companies, skills, job vacancies, applications, notifications, training programs, and unemployment statistics.

## Project Repository

GitHub: https://github.com/lailifofl/SkillBridge

## Project Description

SkillBridge was developed as part of the Database Technology Final Project at BINUS University.

The project demonstrates the implementation of a database-driven web application with data management operations and relational database functionality.
