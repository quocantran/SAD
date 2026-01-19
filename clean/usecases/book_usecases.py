"""
Book Use Cases - Application business logic for book operations
"""

from typing import List, Optional
from dataclasses import dataclass
from domain.entities import Book
from interfaces.repositories import BookRepositoryInterface


@dataclass
class GetBooksInput:
    search: str = ""
    sort_by: str = "title"


@dataclass
class GetBooksOutput:
    books: List[Book]
    search: str
    sort_by: str


class GetBooksUseCase:
    """Use case for getting book list"""
    
    def __init__(self, book_repo: BookRepositoryInterface):
        self.book_repo = book_repo
    
    def execute(self, input_data: GetBooksInput) -> GetBooksOutput:
        # Get books
        if input_data.search:
            books = self.book_repo.search(input_data.search)
        else:
            books = self.book_repo.get_all()
        
        # Sort books
        if input_data.sort_by == 'price_asc':
            books = sorted(books, key=lambda b: b.price)
        elif input_data.sort_by == 'price_desc':
            books = sorted(books, key=lambda b: b.price, reverse=True)
        elif input_data.sort_by == 'author':
            books = sorted(books, key=lambda b: b.author)
        else:  # default: title
            books = sorted(books, key=lambda b: b.title)
        
        return GetBooksOutput(
            books=books,
            search=input_data.search,
            sort_by=input_data.sort_by
        )


class GetBookDetailUseCase:
    """Use case for getting book detail"""
    
    def __init__(self, book_repo: BookRepositoryInterface):
        self.book_repo = book_repo
    
    def execute(self, book_id: int) -> Optional[Book]:
        return self.book_repo.get_by_id(book_id)
