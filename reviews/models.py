
from django.db import models
from django.conf import settings


class Product(models.Model):

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="products"
    )

    name = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Review(models.Model):

    SENTIMENT_CHOICES = [
        ("positive", "Positive"),
        ("negative", "Negative"),
        ("neutral", "Neutral"),
    ]

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="reviews"
    )

    text = models.TextField()

    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True
    )

    review_date = models.DateField(
        null=True,
        blank=True
    )

    sentiment = models.CharField(
        max_length=10,
        choices=SENTIMENT_CHOICES
    )

    confidence = models.FloatField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} - {self.sentiment}"


class AspectSentiment(models.Model):

    SENTIMENT_CHOICES = [
        ("positive", "Positive"),
        ("negative", "Negative"),
        ("neutral", "Neutral"),
    ]

    review = models.ForeignKey(
        Review,
        on_delete=models.CASCADE,
        related_name="aspect_sentiments"
    )

    aspect = models.CharField(max_length=50)

    sentiment = models.CharField(
        max_length=10,
        choices=SENTIMENT_CHOICES
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["review", "aspect"],
                name="unique_review_aspect"
            )
        ]

    def __str__(self):
        return f"{self.aspect} - {self.sentiment}"
