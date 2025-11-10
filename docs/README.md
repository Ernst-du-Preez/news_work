# News Platform Documentation

This directory contains the Sphinx documentation for the News Platform Django application.

## Building the Documentation

### Prerequisites

Make sure you have Sphinx installed:

```bash
pip install sphinx
```

### Building HTML Documentation

**On Windows:**
```bash
make.bat html
```

**On Linux/Mac:**
```bash
make html
```

### Viewing the Documentation

After building, open the documentation in your browser:

```bash
# Windows
start _build/html/index.html

# Linux
xdg-open _build/html/index.html

# Mac
open _build/html/index.html
```

Or simply navigate to `_build/html/index.html` in your file explorer.

## Documentation Structure

- `index.rst` - Main documentation entry point
- `modules.rst` - Auto-generated API documentation
- `installation.rst` - Installation guide
- `usage.rst` - User and API usage guide
- `conf.py` - Sphinx configuration file

## Cleaning Build Files

To remove previously built documentation:

**Windows:**
```bash
make.bat clean
```

**Linux/Mac:**
```bash
make clean
```

## Rebuilding Documentation

To rebuild from scratch:

```bash
make.bat clean
make.bat html
```

## Documentation Features

- Auto-generated API documentation from Python docstrings
- Installation instructions
- Usage guide for users and API consumers
- Search functionality
- Module index
- Cross-references

## Updating Documentation

1. Edit the `.rst` files in this directory
2. Add docstrings to your Python code
3. Rebuild the documentation using `make html`
4. Check the output in `_build/html/`

## Troubleshooting

**Sphinx not found:**
```bash
pip install sphinx
```

**Django import errors:**
Make sure the parent directory is in your Python path (already configured in conf.py)

**Missing modules:**
Install all project requirements:
```bash
pip install -r ../requirements.txt
```

## Generated Files

The `_build/` directory contains the generated documentation. This directory is typically excluded from version control (see `.gitignore`).

## Additional Resources

- [Sphinx Documentation](https://www.sphinx-doc.org/)
- [reStructuredText Primer](https://www.sphinx-doc.org/en/master/usage/restructuredtext/basics.html)
- [Django Documentation Best Practices](https://docs.djangoproject.com/en/stable/)
