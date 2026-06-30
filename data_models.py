import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import UniqueConstraint

db = SQLAlchemy()

class Author(db.Model):
  id: Mapped[int] = mapped_column(primary_key=True)
  name: Mapped[str]
  birth_date: Mapped[datetime.date]
  date_of_death: Mapped[datetime.date | None]
  books: Mapped[list["Book"]] = relationship(back_populates="author")

  # Define the multi-column uniqueness rule
  __table_args__ = (
      UniqueConstraint('name', 'birth_date', 'date_of_death', name='uq_author_identity'),
  )

  def __str__(self):
    return f"Author(id = {self.id}, name = {self.name}, birth_date = {self.birth_date}, date_of_death = {self.date_of_death})"
  
  def __repr__(self):
    return f"Author(id = {self.id}, name = {self.name}, birth_date = {self.birth_date}, date_of_death = {self.date_of_death})"

class Book(db.Model):
  id: Mapped[int] = mapped_column(primary_key=True)
  isbn: Mapped[str]
  title: Mapped[str]
  publication_year: Mapped[int | None]
  author_id: Mapped[int] = mapped_column(db.ForeignKey('author.id'))
  author: Mapped["Author"] = relationship(back_populates="books")

  # Define the multi-column uniqueness rule
  __table_args__ = (
      UniqueConstraint('title', 'isbn', 'publication_year', 'author_id', name='uq_book_identity'),
  )

  def __str__(self):
    return f"Book(id = {self.id}, title = {self.title}, publication_year = {self.publication_year}, author_id = {self.author_id})"
  
  def __repr__(self):
    return f"Book(id = {self.id}, title = {self.title}, publication_year = {self.publication_year}, author_id = {self.author_id})"