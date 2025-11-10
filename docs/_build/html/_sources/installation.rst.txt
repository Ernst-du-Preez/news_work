.. _installation:

Installation Guide
==================

This guide will help you set up the News Platform on your local machine.


Prerequisites
-------------

Before you begin, ensure you have the following installed:

* Python 3.8 or higher
* pip (Python package installer)
* virtualenv (recommended)
* Git


Step-by-Step Installation
--------------------------

1. Clone the Repository
~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   git clone <repository-url>
   cd news_project


2. Create Virtual Environment
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   # Create virtual environment
   python -m venv .venv

   # Activate virtual environment
   # On Windows:
   .venv\Scripts\activate

   # On Linux/Mac:
   source .venv/bin/activate


3. Install Dependencies
~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   pip install -r requirements.txt


4. Database Setup
~~~~~~~~~~~~~~~~~

.. code-block:: bash

   # Apply database migrations
   python manage.py migrate

   # Create superuser (optional)
   python manage.py createsuperuser


5. Collect Static Files
~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   python manage.py collectstatic


6. Run Development Server
~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: bash

   python manage.py runserver


The application will be available at http://127.0.0.1:8000/


Docker Installation (Alternative)
----------------------------------

If you prefer using Docker:

.. code-block:: bash

   # Build the Docker image
   docker build -t news_platform .

   # Run the container
   docker run -p 8000:8000 news_platform


Configuration
-------------

Environment Variables
~~~~~~~~~~~~~~~~~~~~

Create a ``.env`` file in the project root with:

.. code-block:: text

   DEBUG=True
   SECRET_KEY=your-secret-key-here
   DATABASE_URL=sqlite:///db.sqlite3


Troubleshooting
---------------

Common Issues
~~~~~~~~~~~~~

**ModuleNotFoundError**
   Make sure your virtual environment is activated and all dependencies are installed.

**Database errors**
   Try deleting ``db.sqlite3`` and running migrations again.

**Static files not loading**
   Run ``python manage.py collectstatic`` again.


For more help, please refer to the Django documentation or open an issue on GitHub.
