#!/usr/bin/env python3
"""
Simple file-backed Library Manager (Core Python 3.x)

Usage examples:
  python library_manager.py add "The Hobbit" "J.R.R. Tolkien"
  python library_manager.py borrow "The Hobbit" --borrower "Alice"
  python library_manager.py return "The Hobbit"
  python library_manager.py list --available
  python library_manager.py list --borrowed

This script stores books in a CSV text file with columns:
  title,author,available,borrower

- available: 1 = available, 0 = borrowed
- Titles are unique (case-insensitive)
"""

import csv
import os
import argparse
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Book:
    title: str
    author: str
    available: bool = True
    borrower: str = ""


class Library:
    HEADER = ["title", "author", "available", "borrower"]

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.books: List[Book] = []
        self._load()

    def _load(self):
        self.books = []
        if not os.path.exists(self.filepath):
            # create file with header
            with open(self.filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(self.HEADER)
            return
        with open(self.filepath, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                title = (row.get("title") or "").strip()
                if not title:
                    continue
                author = (row.get("author") or "").strip()
                available = (row.get("available") or "1").strip()
                borrower = (row.get("borrower") or "").strip()
                self.books.append(
                    Book(
                        title=title,
                        author=author,
                        available=(available == "1"),
                        borrower=borrower,
                    )
                )

    def _save(self):
        tmp = self.filepath + ".tmp"
        with open(tmp, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(self.HEADER)
            for b in self.books:
                writer.writerow([b.title, b.author, "1" if b.available else "0", b.borrower or ""])
        os.replace(tmp, self.filepath)  # atomic replace on most OSes

    def _find(self, title: str) -> Optional[Book]:
        t = title.strip().lower()
        for b in self.books:
            if b.title.strip().lower() == t:
                return b
        return None

    def add_book(self, title: str, author: str):
        if self._find(title):
            raise ValueError(f'Book with title "{title}" already exists.')
        self.books.append(Book(title=title.strip(), author=author.strip()))
        self._save()

    def borrow_book(self, title: str, borrower: str = ""):
        b = self._find(title)
        if not b:
            raise ValueError(f'Book "{title}" not found.')
        if not b.available:
            raise ValueError(f'Book "{title}" is already borrowed.')
        b.available = False
        b.borrower = borrower.strip()
        self._save()

    def return_book(self, title: str):
        b = self._find(title)
        if not b:
            raise ValueError(f'Book "{title}" not found.')
        if b.available:
            raise ValueError(f'Book "{title}" is not borrowed.')
        b.available = True
        b.borrower = ""
        self._save()

    def list_available(self) -> List[Book]:
        return [b for b in self.books if b.available]

    def list_borrowed(self) -> List[Book]:
        return [b for b in self.books if not b.available]


def print_books(books: List[Book]):
    if not books:
        print("(none)")
        return
    for b in books:
        if b.available:
            print(f"- {b.title} by {b.author}")
        else:
            borrower = f" (borrower: {b.borrower})" if b.borrower else " (borrowed)"
            print(f"- {b.title} by {b.author}{borrower}")


def main():
    parser = argparse.ArgumentParser(description="Simple file-backed Library Manager")
    parser.add_argument("--file", "-f", default="library_db.csv", help="path to data file (CSV)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="Add a new book")
    p_add.add_argument("title")
    p_add.add_argument("author")

    p_borrow = sub.add_parser("borrow", help="Borrow a book")
    p_borrow.add_argument("title")
    p_borrow.add_argument("--borrower", "-b", default="")

    p_return = sub.add_parser("return", help="Return a borrowed book")
    p_return.add_argument("title")

    p_list = sub.add_parser("list", help="List books")
    g = p_list.add_mutually_exclusive_group()
    g.add_argument("--available", action="store_true", help="Show available books only")
    g.add_argument("--borrowed", action="store_true", help="Show borrowed books only")

    args = parser.parse_args()
    lib = Library(args.file)

    try:
        if args.cmd == "add":
            lib.add_book(args.title, args.author)
            print(f'Added "{args.title}" by {args.author}.')
        elif args.cmd == "borrow":
            lib.borrow_book(args.title, args.borrower)
            print(f'Borrowed "{args.title}"{(" to " + args.borrower) if args.borrower else ""}.')
        elif args.cmd == "return":
            lib.return_book(args.title)
            print(f'Returned "{args.title}".')
        elif args.cmd == "list":
            if args.available:
                print_books(lib.list_available())
            elif args.borrowed:
                print_books(lib.list_borrowed())
            else:
                print("Available:")
                print_books(lib.list_available())
                print("\nBorrowed:")
                print_books(lib.list_borrowed())
    except ValueError as e:
        print("Error:", e)


if __name__ == "__main__":
    main()
