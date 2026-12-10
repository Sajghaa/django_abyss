from django.contrib import admin
from .models import (
    Author,
    Publisher,
    Book,
    BookCopy,
    Member,
    BorrowRecord,
)


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name", "email")
    search_fields = ("name", "email")


@admin.register(Publisher)
class PublisherAdmin(admin.ModelAdmin):
    list_display = ("name", "address")
    search_fields = ("name",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "author",
        "publisher",
        "publication_year",
        "genre",
    )
    list_filter = ("genre", "publication_year")
    search_fields = (
        "title",
        "isbn",
        "author__name",
    )


@admin.register(BookCopy)
class BookCopyAdmin(admin.ModelAdmin):
    list_display = (
        "book",
        "copy_number",
        "status",
    )
    list_filter = ("status",)
    search_fields = ("book__title",)


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "email",
        "phone",
        "membership_date",
    )
    search_fields = (
        "name",
        "email",
        "phone",
    )


@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = (
        "member",
        "book_copy",
        "borrow_date",
        "due_date",
        "return_date",
        "fine_amount",
    )
    list_filter = (
        "borrow_date",
        "return_date",
    )
    search_fields = (
        "member__name",
        "book_copy__book__title",
    )