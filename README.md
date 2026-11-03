# AI-Enabled Sustainable Development Intelligence Platform

A web-based platform designed around the United Nations' 17 Sustainable Development Goals (SDGs), enabling users to explore sustainability challenges, share ideas, and participate in discussions.

## 1. Project Overview

The AI-Enabled Sustainable Development Intelligence Platform is a web application developed to encourage awareness and discussion of sustainability-related issues.

The platform provides an interactive environment where users can explore the 17 Sustainable Development Goals, publish ideas, discuss challenges, and organize sustainability-related content.

The project focuses on creating a foundation for future intelligent analysis and SDG-based recommendations.

## 2. Objectives

- Provide information about the 17 Sustainable Development Goals.
- Allow users to register and access the platform.
- Enable users to publish sustainability-related ideas.
- Support discussions through comments.
- Organize posts according to SDGs and tags.
- Provide search, filtering, and sorting functionality.
- Establish a foundation for future AI-assisted sustainability analysis.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Flask | Backend web framework |
| HTML | Webpage structure |
| CSS | User interface styling |
| SQLite | Database management |
| Jinja | Dynamic HTML rendering |
| VS Code | Development environment |

## 4. Implemented Features

### SDG Exploration
- Homepage displaying the 17 Sustainable Development Goals.
- Individual pages for exploring SDGs.

### User Authentication
- User registration.
- User login and logout.
- Password hashing.
- Session-based authentication.

### Discussion Forum
- Creation of sustainability-related posts.
- Association of posts with specific SDGs.
- Individual post detail pages.
- Commenting functionality.

### Post Management
- Editing personal posts.
- Deleting personal posts.
- Post ownership verification.

### Search and Organization
- Searching posts by title and content.
- SDG-based filtering.
- Sorting posts by newest and oldest.
- Tag-based organization and filtering support in the backend.

### Tag Management
- Comma-separated tags.
- Lowercase tag normalization.
- Duplicate tag removal.
- Support for multiple tags per post.

Note: Complete frontend integration and end-to-end verification of tag functionality should be confirmed against the current application before describing them as fully tested.

## 5. Project Structure

```text
sdg-intelligence-platform/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── index.html
│   ├── sdg.html
│   ├── register.html
│   ├── login.html
│   ├── forum.html
│   ├── post_detail.html
│   └── edit_post.html
│
├── static/
│   └── style.css
│
└── sdg_platform.db
```

The database file shown above is created locally and should not be committed if it contains private user information.

## 6. Installation and Execution

### Prerequisites
- Python installed.
- Git installed.
- VS Code or another suitable code editor.

### Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/sdg-intelligence-platform.git
```

### Enter the Project Directory

```bash
cd sdg-intelligence-platform
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run the Application

```bash
python app.py
```

Open the application in a browser:

```text
http://127.0.0.1:5000/
```

The exact installation steps may be updated if additional dependencies are introduced.

## 7. Database

SQLite is used to store application data, including user accounts, posts, and comments.

The application includes database initialization and migration logic for its supported features.

Local database files are excluded from version control to avoid uploading private user information.

## 8. Testing

Development testing has included:

- User registration and login workflows.
- Post creation.
- Comment functionality.
- Post editing and deletion.
- Post ownership validation.
- Input validation.
- Comment handling during post deletion.

Search, filtering, sorting, and tag functionality should be tested against the current application before claiming complete end-to-end verification.

## 9. Current Limitations

- The application is currently developed for local execution.
- SQLite is intended for the current small-scale application.
- Advanced AI-based analysis and recommendation features are not yet implemented.
- Advanced content moderation is not included.
- Production deployment and large-scale performance have not been established.

## 10. Future Development

Potential future enhancements include:

- AI-assisted SDG classification.
- Cross-sector and cross-SDG relationship analysis.
- Intelligent sustainability roadmaps.
- Idea-to-action recommendations.
- Collaboration recommendations.
- Sustainability impact analytics.

These are proposed enhancements and should not be interpreted as completed functionality.

## 11. Project Status

The project currently contains a Flask-based web application with SDG exploration, user authentication, discussion forum functionality, post management, and backend support for search and content organization.

Further integration, testing, and intelligent feature development are part of the ongoing project.

---

**Project:** AI-Enabled Sustainable Development Intelligence Platform