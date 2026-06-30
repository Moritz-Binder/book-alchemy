from flask import Flask
from flask import request, render_template, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
import os
from data_models import db, Author, Book
from datetime import datetime
import datetime as dt
from sqlalchemy.orm import joinedload

app = Flask(__name__)
app.secret_key = 'super-secret-key-change-this-in-production'

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, 'data/library.sqlite')}"
db.init_app(app)

# only run when initializing!
# with app.app_context():
#  db.create_all()

# books_data = [
#     {
#         "title": "The Great Gatsby",
#         "isbn": "9780743273565",
#         "publication_year": 1925,
#         "author_name": "F. Scott Fitzgerald",
#         "birth_date": "1896-09-24",
#         "date_of_death": "1940-12-21"
#     },
#     {
#         "title": "To Kill a Mockingbird",
#         "isbn": "9780446310789",
#         "publication_year": 1960,
#         "author_name": "Harper Lee",
#         "birth_date": "1926-04-28",
#         "date_of_death": "2016-02-19"
#     },
#     {
#         "title": "1984",
#         "isbn": "9780451524935",
#         "publication_year": 1949,
#         "author_name": "George Orwell",
#         "birth_date": "1903-06-25",
#         "date_of_death": "1950-01-21"
#     },
#     {
#         "title": "The Hobbit",
#         "isbn": "9780261103344",
#         "publication_year": 1937,
#         "author_name": "J.R.R. Tolkien",
#         "birth_date": "1892-01-03",
#         "date_of_death": "1973-09-02"
#     },
#     {
#         "title": "Harry Potter and the Sorcerer's Stone",
#         "isbn": "9780590353428",
#         "publication_year": 1997,
#         "author_name": "J.K. Rowling",
#         "birth_date": "1965-07-31",
#         "date_of_death": None
#     },
#     {
#         "title": "Pride and Prejudice",
#         "isbn": "9780141439518",
#         "publication_year": 1813,
#         "author_name": "Jane Austen",
#         "birth_date": "1775-12-16",
#         "date_of_death": "1817-07-18"
#     },
#     {
#         "title": "The Catcher in the Rye",
#         "isbn": "9780316769174",
#         "publication_year": 1951,
#         "author_name": "J.D. Salinger",
#         "birth_date": "1919-01-01",
#         "date_of_death": "2010-01-27"
#     },
#     {
#         "title": "Brave New World",
#         "isbn": "9780060850524",
#         "publication_year": 1932,
#         "author_name": "Aldous Huxley",
#         "birth_date": "1894-07-26",
#         "date_of_death": "1963-11-22"
#     },
#     {
#         "title": "The Alchemist",
#         "isbn": "9780062315007",
#         "publication_year": 1988,
#         "author_name": "Paulo Coelho",
#         "birth_date": "1947-08-24",
#         "date_of_death": None
#     },
#     {
#         "title": "Frankenstein",
#         "isbn": "9780141439471",
#         "publication_year": 1818,
#         "author_name": "Mary Shelley",
#         "birth_date": "1797-08-30",
#         "date_of_death": "1851-02-01"
#     }
# ]
# for book in books_data:
#    with app.app_context():
#     try:
#         date_of_death=datetime.strptime(book['date_of_death'], "%Y-%m-%d").date()
#     except:
#         date_of_death=None

#     new_author = Author(
#         name=str(book['author_name']),
#         birth_date=datetime.strptime(book['birth_date'], "%Y-%m-%d").date(),
#         date_of_death=date_of_death
#     )
#     db.session.add(new_author)
#     db.session.commit()

#     new_book = Book(
#         title=book['title'],
#         isbn=book['isbn'],
#         publication_year=int(book['publication_year']) if book['publication_year'] else None,
#         author_id=int(new_author.id)
#     )
#     db.session.add(new_book)

#     db.session.commit()

# only run when initializing! until here!


@app.route('/add_author', methods=['GET','POST'])
def add_author():
  if request.method == 'GET':
    return render_template('add_author.html')
  if request.method == 'POST':
    name = request.form.get('name')
    birthdate = request.form.get('birthdate')
    date_of_death = request.form.get('date_of_death', None)

    try:
        date_of_death=datetime.strptime(date_of_death, "%Y-%m-%d").date()
    except:
        date_of_death=None

    with app.app_context():
    
      # Instantiate the Model Object
      new_author = Author(
          name=str(name),
          birth_date=datetime.strptime(birthdate, "%Y-%m-%d").date(),
          date_of_death=date_of_death
      )
      
      # Add the object to the session (Staging area)
      db.session.add(new_author)
      
      # Commit the session (Flushes changes and writes permanently to SQLite)
      try:
          db.session.commit()
          flash(f'Success! "{name}" has been added to the database.', 'success')
          return redirect(url_for('add_author'))
      except Exception as e:
          db.session.rollback()  # Resets the staging area back to safety
          flash(f'Failure! "{name}" has not been added to the database.', 'Failure')
          return redirect(url_for('add_author'))

@app.route('/add_book', methods=['GET','POST'])
def add_book():
    if request.method == 'POST':
        # Grab data from the form (including the dropdown value)
        title = request.form.get('title')
        isbn = request.form.get('isbn')
        pub_year = request.form.get('publication_year')
        author_id = request.form.get('author_id') # This pulls the author.id integer!

        if author_id == "new_author":
            name = request.form.get('author_name')
            birthdate = request.form.get('birthdate')
            date_of_death = request.form.get('date_of_death', None)

            try:
               date_of_death=datetime.strptime(date_of_death, "%Y-%m-%d").date()
            except:
               date_of_death=None

            # Instantiate the Model Object
            new_author = Author(
                name=str(name),
                birth_date=datetime.strptime(birthdate, "%Y-%m-%d").date(),
                date_of_death=date_of_death
            )
            
            # Add the object to the session (Staging area)
            db.session.add(new_author)
            # Commit the session (Flushes changes and writes permanently to SQLite)
            try:
                db.session.commit()
                author_id = new_author.id
            except Exception as e:
                db.session.rollback()  # Resets the staging area back to safety
                flash(f'Failure! "{title}" has not been added to the database.', 'Failure')
                return redirect(url_for('add_book'))

        # Create and save the new book record
        new_book = Book(
            title=title,
            isbn=isbn,
            publication_year=int(pub_year) if pub_year else None,
            author_id=int(author_id)
        )
        db.session.add(new_book)
        # Commit the session (Flushes changes and writes permanently to SQLite)
        try:
            db.session.commit()
            flash(f'Success! "{title}" has been added to the database.', 'success')
            return redirect(url_for('add_book'))
        except Exception as e:
            db.session.rollback()  # Resets the staging area back to safety
            flash(f'Failure! "{title}" has not been added to the database.', 'Failure')
            return redirect(url_for('add_book'))
        
    # For GET requests: Fetch all authors so the dropdown can display them
    authors = Author.query.all()
    return render_template('add_book.html', authors=authors)
      
@app.route('/', methods=['GET'])
def home():
    # Grab both parameters from the URL
    sort_by = request.args.get('sort_by', 'title')
    search_query = request.args.get('search', '').strip()
    
    # Base query with eager loading
    query = db.select(Book).options(joinedload(Book.author))
    
    # If there's a search term, filter results (SQL LIKE equivalent)
    if search_query:
        # ilike() makes the search case-insensitive (e.g., 'gatsby' matches 'The Great Gatsby')
        # We search both Book Title OR Author Name to be extra helpful!
        query = query.join(Author).where(
            Book.title.ilike(f"%{search_query}%") | Author.name.ilike(f"%{search_query}%")
        )
    
    # Apply sorting criteria
    if sort_by == 'author':
        # If we didn't join Author in the search block above, we join it here safely
        if not search_query: 
            query = query.join(Author)
        query = query.order_by(Author.name)
    elif sort_by == 'year':
        query = query.order_by(Book.publication_year.desc())
    else:
        query = query.order_by(Book.title)
        
    # Execute query
    books = db.session.execute(query).scalars().all()
    
    # Pass variables back so the HTML inputs can remember what was searched/sorted
    return render_template('home.html', books=books, current_sort=sort_by, current_search=search_query)

@app.route('/book/<int:id>', methods=['POST']) # run it as a POST method because the HTML Forms do not suppot DELETE
def delete_book(id):
    # Fetch the book by its ID
    book = db.session.get(Book, id)
    
    if book:
        title = book.title
        # Tell the session to delete the object
        db.session.delete(book)
        # Commit the changes to the database permanently
        db.session.commit()
        
        flash(f'"{title}" has been successfully removed from your library.', 'success')
    else:
        flash('Action failed: Book could not be found.', 'danger')
        
    # Redirect back to your home view grid
    return redirect(url_for('home'))
    

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)