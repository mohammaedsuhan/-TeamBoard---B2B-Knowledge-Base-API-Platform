from django.core.management.base import BaseCommand
from api.models import KBEntry

class Command(BaseCommand):
    help = 'Seeds the database with initial KB entries'

    def handle(self, *args, **options):
        entries = [
            {
                "question": "What is select_related in Django ORM?",
                "answer": "select_related performs a SQL JOIN and fetches related objects in a single query to reduce database queries.",
                "category": KBEntry.Category.DATABASE
            },
            {
                "question": "How does transaction.atomic() work?",
                "answer": "transaction.atomic() ensures that a block of database operations runs within a single transaction. It rolls back everything if an error occurs.",
                "category": KBEntry.Category.DATABASE
            },
            {
                "question": "When should I use Q objects?",
                "answer": "Use Q objects for complex queries in Django, such as OR operations like Q(question__icontains=search_term) | Q(answer__icontains=search_term).",
                "category": KBEntry.Category.DATABASE
            },
            {
                "question": "What is a JWT token?",
                "answer": "A JWT token is an open standard (RFC 7519) that defines a compact and self-contained way for securely transmitting information as a JSON object, widely used for authentication.",
                "category": KBEntry.Category.API
            },
            {
                "question": "How to use simplejwt in Django REST Framework?",
                "answer": "Configure SimpleJWT in settings.py and add JWTAuthentication to DEFAULT_AUTHENTICATION_CLASSES. This secures endpoints by default.",
                "category": KBEntry.Category.API
            },
            {
                "question": "What is AWS EC2?",
                "answer": "AWS EC2 provides resizable compute capacity in the cloud, allowing users to rent virtual computers (instances) to run their applications.",
                "category": KBEntry.Category.CLOUD
            },
            {
                "question": "What is Docker and how does it compare to VMs?",
                "answer": "Docker packages an application and its dependencies in a virtual container that can run on any server, sharing the host OS kernel instead of virtualizing the hardware.",
                "category": KBEntry.Category.CLOUD
            },
            {
                "question": "What is Django middleware?",
                "answer": "Middleware is a framework of hooks into Django's request/response processing. It's a light, low-level plugin system for globally altering Django's input or output.",
                "category": KBEntry.Category.FRAMEWORK
            },
            {
                "question": "How do Django signals work?",
                "answer": "Django includes a signal dispatcher that helps decoupled applications get notified when actions occur elsewhere in the framework, such as the post_save signal.",
                "category": KBEntry.Category.FRAMEWORK
            },
            {
                "question": "What is REST API design best practices?",
                "answer": "Best practices include using proper HTTP methods (GET, POST, PUT, DELETE), using clear URL paths, returning standard status codes, and securing endpoints with authentication.",
                "category": KBEntry.Category.GENERAL
            },
            {
                "question": "What is connection pooling in database clients?",
                "answer": "Connection pooling maintains a cache of database connections that can be reused, reducing the overhead of opening and closing connections to database servers.",
                "category": KBEntry.Category.GENERAL
            }
        ]

        created_count = 0
        for entry_data in entries:
            # Check if this question already exists to avoid duplicates
            if not KBEntry.objects.filter(question=entry_data["question"]).exists():
                KBEntry.objects.create(**entry_data)
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f"Successfully seeded {created_count} KB entries."))
