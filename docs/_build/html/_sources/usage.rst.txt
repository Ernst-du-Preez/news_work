.. _usage:

Usage Guide
===========

This guide explains how to use the News Platform application.


User Guide
----------

Registration and Login
~~~~~~~~~~~~~~~~~~~~~~

1. Navigate to the registration page
2. Fill in your details (username, email, password)
3. Submit the registration form
4. Log in with your credentials


Browsing Articles
~~~~~~~~~~~~~~~~~

* Visit the home page to see all published articles
* Click on an article title to read the full content
* Use the search functionality to find specific articles
* Filter articles by category or date


Creating Articles
~~~~~~~~~~~~~~~~

1. Log in to your account
2. Navigate to "Create Article" or "Submit Article"
3. Fill in the article details:
   
   * Title
   * Content
   * Category (optional)
   * Tags (optional)

4. Submit the article for publication


Managing Your Articles
~~~~~~~~~~~~~~~~~~~~~

* View your articles from your profile page
* Edit articles by clicking the "Edit" button
* Delete articles you no longer want
* Track views and likes on your articles


Commenting
~~~~~~~~~~

* Read an article and scroll to the comments section
* Type your comment in the text box
* Submit your comment
* Edit or delete your own comments


Liking Articles
~~~~~~~~~~~~~~

* Click the "Like" button on any article
* Unlike by clicking the button again
* View the number of likes on each article


API Guide
---------

The News Platform provides a RESTful API for programmatic access.


Authentication
~~~~~~~~~~~~~~

Most API endpoints require authentication using tokens or session authentication.

.. code-block:: bash

   # Get authentication token
   curl -X POST http://localhost:8000/api/token/ \
     -H "Content-Type: application/json" \
     -d '{"username": "your_username", "password": "your_password"}'


API Endpoints
~~~~~~~~~~~~~

**Articles**

* ``GET /api/articles/`` - List all articles
* ``GET /api/articles/{id}/`` - Retrieve specific article
* ``POST /api/articles/`` - Create new article (authenticated)
* ``PUT /api/articles/{id}/`` - Update article (authenticated)
* ``DELETE /api/articles/{id}/`` - Delete article (authenticated)


**Comments**

* ``GET /api/comments/`` - List all comments
* ``POST /api/comments/`` - Create new comment (authenticated)


**Users**

* ``GET /api/users/`` - List users
* ``GET /api/users/{id}/`` - Retrieve user profile


Example API Requests
~~~~~~~~~~~~~~~~~~~

List Articles
^^^^^^^^^^^^^

.. code-block:: bash

   curl http://localhost:8000/api/articles/


Create Article
^^^^^^^^^^^^^^

.. code-block:: bash

   curl -X POST http://localhost:8000/api/articles/ \
     -H "Authorization: Token your_token_here" \
     -H "Content-Type: application/json" \
     -d '{
       "title": "My Article",
       "content": "Article content here",
       "category": "Technology"
     }'


Admin Guide
-----------

Accessing Admin Panel
~~~~~~~~~~~~~~~~~~~~~

1. Navigate to ``/admin/``
2. Log in with superuser credentials
3. Manage users, articles, comments, etc.


Managing Content
~~~~~~~~~~~~~~~

* Approve or reject submitted articles
* Moderate comments
* Manage user accounts
* View site statistics


Best Practices
--------------

For Users
~~~~~~~~~

* Write clear, informative article titles
* Format content for readability
* Be respectful in comments
* Report inappropriate content


For Developers
~~~~~~~~~~~~~~

* Follow Django best practices
* Write tests for new features
* Document your code
* Use version control properly


Tips and Tricks
---------------

* Use keyboard shortcuts for faster navigation
* Bookmark your favorite articles
* Follow authors you enjoy
* Check notifications regularly
