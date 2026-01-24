"""
BookDAO - Data Access Object cho Book
Theo thiết kế UML:
    + updateBook()
"""
from typing import List, Optional
from store.models.book.book import Book
from store.models.book.category import Category


class BookDAO:
    """
    BookDAO - Lớp truy cập dữ liệu cho Book
    Thực hiện các thao tác CRUD với bảng books
    """

    def get_all_books(self) -> List[Book]:
        """Lấy tất cả sách"""
        return list(Book.objects.select_related('category').all())

    def get_book_by_id(self, book_id: int) -> Optional[Book]:
        """Lấy sách theo ID"""
        try:
            return Book.objects.select_related('category').get(id=book_id)
        except Book.DoesNotExist:
            return None

    def get_books_by_category(self, category_id: int) -> List[Book]:
        """Lấy sách theo danh mục"""
        return list(Book.objects.filter(category_id=category_id))

    def search_books(self, keyword: str) -> List[Book]:
        """Tìm kiếm sách theo từ khóa"""
        from django.db.models import Q
        return list(Book.objects.filter(
            Q(title__icontains=keyword) | Q(author__icontains=keyword)
        ))

    def create_book(self, title: str, author: str, price: float, stock: int = 0, 
                    description: str = '', category_id: int = None) -> Book:
        """Tạo sách mới"""
        book = Book(
            title=title,
            author=author,
            price=price,
            stock=stock,
            description=description,
            category_id=category_id
        )
        book.save()
        return book

    def update_book(self, book_id: int, **kwargs) -> Optional[Book]:
        """
        Cập nhật thông tin sách - theo thiết kế UML
        """
        book = self.get_book_by_id(book_id)
        if book:
            return book.update_book(**kwargs)
        return None

    def delete_book(self, book_id: int) -> bool:
        """Xóa sách"""
        book = self.get_book_by_id(book_id)
        if book:
            book.delete()
            return True
        return False

    def update_stock(self, book_id: int, quantity: int, operation: str = 'add') -> Optional[Book]:
        """
        Cập nhật số lượng tồn kho
        operation: 'add' (nhập kho) hoặc 'subtract' (xuất kho)
        """
        book = self.get_book_by_id(book_id)
        if book:
            if operation == 'add':
                book.increase_stock(quantity)
            elif operation == 'subtract':
                book.decrease_stock(quantity)
            return book
        return None

    def get_all_categories(self) -> List[Category]:
        """Lấy tất cả danh mục"""
        return list(Category.objects.all())

    def create_category(self, type_name: str, description: str = '') -> Category:
        """Tạo danh mục mới"""
        category = Category(type=type_name, description=description)
        category.save()
        return category
