from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone



class Author(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Publisher(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Book(models.Model):
    class GenreChoices(models.IntegerChoices):
        FICTION = 1, "Fiction"
        NON_FICTION = 2, "Non-Fiction"
        SCIENCE = 3, "Science"
        HISTORY = 4, "History"
        FANTASY = 5, "Fantasy"
        MYSTERY = 6, "Mystery"

    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    author = models.ForeignKey(Author, on_delete=models.PROTECT, related_name='books')
    publisher = models.ForeignKey(Publisher, on_delete=models.SET_NULL, null=True, related_name='books')
    publication_year = models.PositiveIntegerField()
    genre = models.IntegerField(choices=GenreChoices.choices, default=GenreChoices.FICTION)

    class Meta:
        unique_together = ('title', 'author')
        indexes = [models.Index(fields=['isbn'])]

    def __str__(self):
        return f"{self.title} by {self.author.name}"


class BookCopy(models.Model):
    class StatusChoices(models.IntegerChoices):
        AVAILABLE = 1, "Available"
        BORROWED = 2, "Borrowed"
        DAMAGED = 3, "Damaged"
        LOST = 4, "Lost"

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='copies')
    copy_number = models.PositiveIntegerField()
    status = models.IntegerField(choices=StatusChoices.choices, default=StatusChoices.AVAILABLE)

    class Meta:
        unique_together = ('book', 'copy_number')

    def __str__(self):
        return f"{self.book.title} - Copy {self.copy_number}"


class Member(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    membership_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.name


class BorrowRecord(models.Model):
    member = models.ForeignKey(Member, on_delete=models.PROTECT, related_name='borrow_records')
    book_copy = models.ForeignKey(BookCopy, on_delete=models.PROTECT, related_name='borrow_records')
    borrow_date = models.DateField(default=timezone.now)
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    fine_amount = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(due_date__gt=models.F('borrow_date')),
                name="library_due_date_after_borrow"
            )
        ]
        indexes = [
            models.Index(fields=['member', 'return_date'])
        ]

    def clean(self):
        if self.return_date and self.return_date < self.borrow_date:
            raise ValidationError("Return date cannot be before borrow date.")

    def save(self, *args, **kwargs):
        if not self.pk:
            if not self.due_date:
                self.due_date = self.borrow_date + timezone.timedelta(days=14)
            self.book_copy.status = BookCopy.StatusChoices.BORROWED
            self.book_copy.save()

        if self.return_date:
            if self.return_date > self.due_date:
                days_late = (self.return_date - self.due_date).days
                self.fine_amount = days_late * 1.00
            self.book_copy.status = BookCopy.StatusChoices.AVAILABLE
            self.book_copy.save()

        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.member.name} borrowed {self.book_copy.book.title} on {self.borrow_date}"