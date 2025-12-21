<img width="863" height="813" alt="{E5211769-8BE3-4E7D-ACAB-66871F79B55E}" src="https://github.com/user-attachments/assets/440f1227-5339-4d1a-be58-4ef5bce233eb" /># MathForces - AI-Powered Math Learning Platform

[![Django](https://img.shields.io/badge/Django-6.0-green.svg)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

MathForces is a comprehensive Vietnamese mathematics learning platform featuring AI-powered grading, practice problems, contests, and teacher analytics.

## ✨ Features

### For Students
- 📚 **Practice Problems** - 12 curated math problems across various topics
- 🏆 **Contests** - Competitive math challenges with leaderboards
- 📝 **Assignments** - Teacher-assigned homework with deadlines
- 💎 **Premium Packages** - Advanced learning materials
- 👥 **Community** - Forum discussions and peer learning
- 🤖 **AI Grading** - Instant feedback with Qwen 7B language model

### For Teachers
- 👨‍🏫 **Class Management** - Create and manage student classes
- 📊 **Analytics Dashboard** - Track student performance with Chart.js visualizations
- 🎯 **AI Insights** - Automated knowledge gap analysis
- 📌 **Assignments** - Create and grade assignments
- 💰 **Premium Packages** - Create paid learning materials
- 📈 **Revenue Tracking** - Monitor package sales

### AI Grading System
- **2-Stage Pipeline**:
  1. **Step Extraction** - Qwen 7B extracts solution steps from markdown
  2. **Rubric Grading** - AI grades based on predefined rubrics with cascade penalty
- **Strict Grading Rules** - Zero tolerance for nonsense, wrong answers capped at 30%
- **Detailed Feedback** - Vietnamese feedback with knowledge gap identification
- **Fallback Support** - Random grading if AI fails

## 🚀 Quick Start

### Prerequisites
- Python 3.13+
- Docker & Docker Compose (optional)

### Local Development

1. **Clone repository**
   ```bash
   git clone https://github.com/thanhbinh55/MathForces.git
   cd mathforces
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup environment**
   ```bash
   copy .env.example .env
   # Edit .env and add your API keys
   ```

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Load sample data** (optional)
   ```bash
   python manage.py generate_rubrics
   python manage.py generate_solution_steps
   ```

7. **Run development server**
   ```bash
   python manage.py runserver
   ```

8. **Access application**
   - Web: http://localhost:8000
   - Admin: http://localhost:8000/admin

### Docker Deployment

1. **Create environment file**
   ```bash
   copy .env.example .env
   ```

2. **Build and run**
   ```bash
   docker-compose up --build
   ```

3. **Access application**
   - Web: http://localhost:8000

## 🧪 Testing

Run the test script to verify core functionality:

```bash
# Windows
.\test_project.ps1

# Linux/Mac
chmod +x test_project.sh
./test_project.sh
```

## 🏗️ Architecture

### Tech Stack
- **Backend**: Django 6.0, Python 3.13
- **Database**: SQLite (dev), PostgreSQL (production)
- **Frontend**: HTML, CSS, JavaScript, Chart.js
- **AI**: HuggingFace Qwen 7B, OpenAI GPT-4o-mini
- **Deployment**: Docker, Docker Compose

### Project Structure
```
mathforces/
├── core/                      # Main Django app
│   ├── management/commands/   # Custom management commands
│   ├── migrations/            # Database migrations
│   ├── analytics_service.py   # Analytics data aggregation
│   ├── huggingface_service.py # AI grading with Qwen
│   ├── insight_generator.py   # AI insights generation
│   ├── models.py              # Database models
│   ├── urls.py                # URL routing
│   └── views.py               # View controllers
├── mathforces/                # Django project settings
├── static/                    # Static files (CSS, JS)
├── templates/                 # HTML templates
├── media/                     # User uploads
├── Dockerfile                 # Docker configuration
├── docker-compose.yml         # Multi-container setup
└── requirements.txt           # Python dependencies
```

## 🤖 AI Configuration

### HuggingFace Setup (Free Tier)
1. Get API key from https://huggingface.co/settings/tokens
2. Add to `.env`:
   ```
   HUGGINGFACE_API_KEY=your_key_here
   AI_BACKEND=huggingface
   AI_GRADING_ENABLED=True
   ```

### OpenAI Setup (Alternative)
1. Get API key from https://platform.openai.com/api-keys
2. Add to `.env`:
   ```
   OPENAI_API_KEY=your_key_here
   AI_BACKEND=openai
   AI_GRADING_ENABLED=True
   ```

**Cost Comparison:**
- HuggingFace: Free (Qwen 7B via InferenceClient)
- OpenAI: ~$0.01-0.05 per submission (gpt-4o-mini)

## 📊 Database Schema

### Key Models
- **CustomUser** - Extended user model (student/teacher)
- **Problem** - Math problems with rubrics and solution steps
- **Submission** - Student solutions with grading details
- **Class** - Teacher-managed student groups
- **Assignment** - Homework assignments
- **Contest** - Competitive challenges
- **PremiumPackage** - Paid learning materials

## 🌐 API Endpoints

### Authentication
- `/login/student/` - Student login
- `/login/teacher/` - Teacher login
- `/register/student/` - Student registration
- `/register/teacher/` - Teacher registration

### Problems & Submissions
- `/practice/` - Problem list
- `/practice/<id>/` - Problem detail
- `/practice/<id>/submit/` - Submit solution

### Analytics
- `/teacher/classes/<id>/analytics/` - Class analytics dashboard
- `/teacher/students/<id>/insights/` - AI insights (AJAX)

## 🔧 Environment Variables

Required:
```env
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:pass@host:port/db  # Docker only
HUGGINGFACE_API_KEY=your-hf-key
```

Optional:
```env
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
AI_GRADING_ENABLED=True
AI_BACKEND=huggingface
OPENAI_API_KEY=your-openai-key
```

## 📦 Management Commands

```bash
# Generate rubrics for all problems
python manage.py generate_rubrics

# Generate solution steps
python manage.py generate_solution_steps

# Create sample data (if needed)
python manage.py loaddata sample_data.json
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Your Name** - *Initial work*

## 🙏 Acknowledgments

- HuggingFace for Qwen 7B model
- Django community
- Chart.js for beautiful visualizations

## 📧 Contact

Project Link: [https://github.com/thanhbinh55/MathForces]([https://github.com/thanbinh55/mathforces](https://github.com/thanhbinh55/MathForces))

---

Made with ❤️ in Vietnam



