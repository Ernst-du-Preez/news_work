# News Application - Design Document

## 1. Project Overview

A Django-based news publishing platform with role-based access control, article approval workflow, and RESTful API.

## 2. Functional Requirements

### 2.1 User Management
- Custom user model with three roles: Reader, Editor, Journalist
- Role-based permissions and group assignments
- User authentication and authorization

### 2.2 Article Management
- Journalists create articles
- Editors approve/reject articles
- Readers view approved articles
- Article versioning and status tracking

### 2.3 Publisher Management
- Publishers can have multiple editors and journalists
- Articles belong to publishers
- Subscription system for readers

### 2.4 Notification System
- Email notifications when articles are approved
- Twitter/X posting of approved articles
- Notify subscribers (publisher and journalist followers)

### 2.5 RESTful API
- Retrieve articles based on user subscriptions
- JWT authentication
- JSON/XML serialization

## 3. Non-Functional Requirements

### 3.1 Security
- Role-based access control (RBAC)
- Permission-based view protection
- Secure password storage
- API authentication with JWT

### 3.2 Performance
- Efficient database queries
- Pagination for article lists
- Caching for frequently accessed data

### 3.3 Usability
- Clean, intuitive UI
- Responsive design
- Clear navigation
- User feedback messages

### 3.4 Scalability
- Normalized database design
- Efficient ORM usage
- Asynchronous task handling (signals)

## 4. Database Design

### 4.1 Entity Relationship Diagram

```
┌─────────────────┐
│   Publisher     │
├─────────────────┤
│ id (PK)         │
│ name            │
│ description     │
│ created_at      │
└─────────────────┘
        │
        │ 1:N
        ▼
┌─────────────────┐         ┌─────────────────┐
│   CustomUser    │◄────────│     Groups      │
├─────────────────┤   N:N   ├─────────────────┤
│ id (PK)         │         │ Reader          │
│ username        │         │ Editor          │
│ email           │         │ Journalist      │
│ role            │         └─────────────────┘
│ publisher (FK)  │
│ created_at      │
└─────────────────┘
        │
        │ N:N (subscriptions)
        ▼
┌─────────────────┐
│  Subscription   │
├─────────────────┤
│ user (FK)       │
│ publisher (FK)  │
│ journalist (FK) │
│ created_at      │
└─────────────────┘
        
┌─────────────────┐
│    Article      │
├─────────────────┤
│ id (PK)         │
│ title           │
│ content         │
│ author (FK)     │
│ publisher (FK)  │
│ is_approved     │
│ approved_by(FK) │
│ approved_at     │
│ created_at      │
│ updated_at      │
└─────────────────┘

┌─────────────────┐
│   Newsletter    │
├─────────────────┤
│ id (PK)         │
│ title           │
│ content         │
│ author (FK)     │
│ publisher (FK)  │
│ is_approved     │
│ approved_by(FK) │
│ sent_at         │
│ created_at      │
└─────────────────┘
```

### 4.2 Normalization

**1NF (First Normal Form):**
- All attributes contain atomic values
- No repeating groups

**2NF (Second Normal Form):**
- All non-key attributes fully dependent on primary key
- Separate tables for Publisher, User, Article, Newsletter

**3NF (Third Normal Form):**
- No transitive dependencies
- Subscription data in separate table
- Author and approved_by as foreign keys (not duplicating user data)

## 5. User Interface Design

### 5.1 Page Structure

```
┌─────────────────────────────────────────┐
│            Navigation Bar               │
│  Logo | Articles | Publishers | Login   │
└─────────────────────────────────────────┘
│                                         │
│         Main Content Area               │
│                                         │
│  ┌───────────────────────────────────┐ │
│  │                                   │ │
│  │     Dynamic Content               │ │
│  │                                   │ │
│  └───────────────────────────────────┘ │
│                                         │
│              Sidebar                    │
│  ┌───────────────────────────────────┐ │
│  │  - Recent Articles                │ │
│  │  - Popular Publishers             │ │
│  │  - Subscriptions                  │ │
│  └───────────────────────────────────┘ │
│                                         │
└─────────────────────────────────────────┘
│            Footer                       │
│  Copyright | Contact | About           │
└─────────────────────────────────────────┘
```

### 5.2 Key Pages

1. **Home Page** - Latest approved articles
2. **Article List** - Paginated article listing
3. **Article Detail** - Full article view
4. **Dashboard (Role-specific)**
   - Reader: Subscriptions, saved articles
   - Journalist: My articles, create new
   - Editor: Pending approvals, all articles
5. **Publisher Page** - Publisher info and articles
6. **Profile Page** - User settings and subscriptions

## 6. API Design

### 6.1 Endpoints

```
Authentication:
POST   /api/v1/auth/login/          - Obtain JWT token
POST   /api/v1/auth/refresh/        - Refresh JWT token

Articles:
GET    /api/v1/articles/            - List subscribed articles
GET    /api/v1/articles/{id}/       - Article detail
GET    /api/v1/articles/publisher/{id}/ - Articles by publisher
GET    /api/v1/articles/journalist/{id}/ - Articles by journalist

Publishers:
GET    /api/v1/publishers/          - List publishers
GET    /api/v1/publishers/{id}/     - Publisher detail

Subscriptions:
GET    /api/v1/subscriptions/       - User's subscriptions
POST   /api/v1/subscriptions/       - Create subscription
DELETE /api/v1/subscriptions/{id}/  - Remove subscription
```

### 6.2 Response Format

```json
{
  "status": "success",
  "data": {
    "articles": [
      {
        "id": 1,
        "title": "Article Title",
        "content": "Content...",
        "author": {
          "id": 1,
          "username": "journalist1"
        },
        "publisher": {
          "id": 1,
          "name": "Publisher Name"
        },
        "created_at": "2025-01-01T12:00:00Z"
      }
    ]
  },
  "pagination": {
    "count": 100,
    "next": "/api/v1/articles/?page=2",
    "previous": null
  }
}
```

## 7. Technology Stack

- **Backend:** Django 5.0+
- **Database:** SQLite (development), PostgreSQL (production recommended)
- **API:** Django REST Framework
- **Authentication:** JWT (djangorestframework-simplejwt)
- **Email:** Django email backend
- **Twitter:** Tweepy
- **Frontend:** Django templates, Bootstrap 5
- **Testing:** Django TestCase, APITestCase

## 8. Security Considerations

1. **Authentication:** Django's built-in authentication + JWT for API
2. **Authorization:** Permission decorators and mixins
3. **CSRF Protection:** Django middleware
4. **SQL Injection:** Django ORM parameterized queries
5. **XSS Protection:** Django template auto-escaping
6. **Sensitive Data:** Environment variables for secrets

## 9. Workflow Diagrams

### 9.1 Article Approval Flow

```
Journalist creates article
         ↓
Article saved (is_approved=False)
         ↓
Editor reviews article
         ↓
    Approve? ──No──→ Article remains unapproved
         │
        Yes
         ↓
is_approved = True
approved_by = editor
approved_at = now()
         ↓
   Signal triggered
         ↓
    ┌────┴────┐
    ↓         ↓
Email to    Post to
subscribers   Twitter/X
```

## 10. Implementation Phases

**Phase 1:** Models and Database
- Create custom user model
- Create all models
- Run migrations

**Phase 2:** Authentication and Authorization
- Set up groups and permissions
- Create user registration
- Implement role-based access

**Phase 3:** Core Functionality
- Article CRUD operations
- Publisher management
- Subscription system

**Phase 4:** Approval Workflow
- Editor dashboard
- Approval views
- Signal handlers

**Phase 5:** API Development
- Serializers
- API views
- Authentication

**Phase 6:** Testing
- Model tests
- View tests
- API tests

**Phase 7:** UI/UX Polish
- Templates
- Styling
- User feedback

## 11. Testing Strategy

### 11.1 Unit Tests
- Model validation
- Custom user methods
- Utility functions

### 11.2 Integration Tests
- Article creation workflow
- Approval process
- Subscription system

### 11.3 API Tests
- Authentication
- Article retrieval based on subscriptions
- Permission checks

### 11.4 Coverage Goals
- Minimum 80% code coverage
- All critical paths tested
- Edge cases handled
