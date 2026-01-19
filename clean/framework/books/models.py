from django.db import models


class BookModel(models.Model):
    """Django ORM model for Book"""
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    price = models.FloatField()
    stock = models.IntegerField()

    class Meta:
        db_table = 'books'

    def __str__(self):
        return self.title
