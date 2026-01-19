from django.core.management.base import BaseCommand
from books.models import Book


class Command(BaseCommand):
    help = 'Seed database with sample books'

    def handle(self, *args, **options):
        # Xóa dữ liệu cũ (optional)
        Book.objects.all().delete()
        
        books_data = [
            {
                'title': 'Clean Code',
                'author': 'Robert C. Martin',
                'price': 350000,
                'stock': 25
            },
            {
                'title': 'The Pragmatic Programmer',
                'author': 'David Thomas, Andrew Hunt',
                'price': 420000,
                'stock': 18
            },
            {
                'title': 'Design Patterns',
                'author': 'Gang of Four',
                'price': 380000,
                'stock': 12
            },
            {
                'title': 'Python Crash Course',
                'author': 'Eric Matthes',
                'price': 290000,
                'stock': 30
            },
            {
                'title': 'Django for Beginners',
                'author': 'William S. Vincent',
                'price': 320000,
                'stock': 22
            },
            {
                'title': 'Fluent Python',
                'author': 'Luciano Ramalho',
                'price': 450000,
                'stock': 15
            },
            {
                'title': 'JavaScript: The Good Parts',
                'author': 'Douglas Crockford',
                'price': 280000,
                'stock': 20
            },
            {
                'title': 'Head First Design Patterns',
                'author': 'Eric Freeman',
                'price': 400000,
                'stock': 16
            },
            {
                'title': 'Refactoring',
                'author': 'Martin Fowler',
                'price': 390000,
                'stock': 14
            },
            {
                'title': 'Introduction to Algorithms',
                'author': 'Thomas H. Cormen',
                'price': 550000,
                'stock': 10
            },
        ]
        
        for book_data in books_data:
            Book.objects.create(**book_data)
            self.stdout.write(f"Created: {book_data['title']}")
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully seeded {len(books_data)} books!')
        )
