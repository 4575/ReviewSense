from ml.predictor import analyze_review
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
import csv
import io
from datetime import datetime
from django.db.models import Count, Q
from .models import Product, Review , AspectSentiment
from .forms import ProductForm, ReviewForm, CSVUploadForm
from .services import save_reviews
from django.contrib import messages
from django.db.models.functions import TruncMonth


@login_required
def dashboard(request):

    products = Product.objects.filter(
        owner=request.user
    )

    return render(
        request,
        "reviews/dashboard.html",
        {"products": products}
    )


@login_required
def add_product(request):

    if request.method == "POST":
        form = ProductForm(request.POST)

        if form.is_valid():
            product = form.save(commit=False)

            product.owner = request.user

            product.save()

            return redirect("dashboard")

    else:
        form = ProductForm()

    return render(
        request,
        "reviews/product_form.html",
        {"form": form, "title": "Add Product"}
    )


@login_required
def edit_product(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        owner=request.user
    )

    if request.method == "POST":
        form = ProductForm(
            request.POST,
            instance=product
        )

        if form.is_valid():
            form.save()

            return redirect("dashboard")

    else:
        form = ProductForm(instance=product)

    return render(
        request,
        "reviews/product_form.html",
        {"form": form, "title": "Edit Product"}
    )


@login_required
@require_POST
def delete_product(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        owner=request.user
    )

    product.delete()

    return redirect("dashboard")



@login_required
def live_analyzer(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        owner=request.user
    )

    result = None
    review_text = ""

    if request.method == "POST":

        review_text = request.POST.get("review_text", "").strip()

        if review_text:
            result = analyze_review(review_text)

    return render(
        request,
        "reviews/analyzer.html",
        {
            "product": product,
            "result": result,
            "review_text": review_text,
        }
    )




@login_required
def product_detail(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        owner=request.user
    )

    if request.method == "POST":
        form = ReviewForm(request.POST)

        if form.is_valid():
            cleaned = form.cleaned_data

            save_reviews(product, [{
                "review_text": cleaned["text"],
                "rating": cleaned["rating"],
                "date": cleaned["review_date"],
            }])

            return redirect("product_detail", product_id=product.id)

    else:
        form = ReviewForm()

    reviews = product.reviews.all().order_by("-created_at")
    total_reviews = reviews.count()

    sentiment_counts = {
        "positive": reviews.filter(sentiment="positive").count(),
        "negative": reviews.filter(sentiment="negative").count(),
        "neutral": reviews.filter(sentiment="neutral").count(),
    }
    aspect_rows = (
        AspectSentiment.objects
        .filter(review__product=product)
        .values("aspect", "sentiment")
        .annotate(count=Count("id"))
        .order_by("aspect")
    )

    aspect_stats = {}

    for row in aspect_rows:
        aspect = row["aspect"]
        sentiment = row["sentiment"]

        if aspect not in aspect_stats:
            aspect_stats[aspect] = {
                "positive": 0,
                "negative": 0,
                "neutral": 0,
            }

        aspect_stats[aspect][sentiment] = row["count"]

    # Identify aspects with negative feedback
    issue_rows = (
        AspectSentiment.objects
        .filter(review__product=product)
        .values("aspect")
        .annotate(
            total=Count("id"),
            negative=Count(
                "id",
                filter=Q(sentiment="negative")
            )
        )
        .filter(negative__gt=0)
    )

    top_issues = []

    for item in issue_rows:
        negative_share = (
                                 item["negative"] / item["total"]
                         ) * 100

        examples = (
            AspectSentiment.objects
            .filter(
                review__product=product,
                aspect=item["aspect"],
                sentiment="negative"
            )
            .select_related("review")
            .values_list("review__text", flat=True)[:2]
        )

        top_issues.append({
            "aspect": item["aspect"],
            "negative_share": round(negative_share, 1),
            "negative_count": item["negative"],
            "examples": list(examples),
        })

    top_issues.sort(
        key=lambda issue: issue["negative_share"],
        reverse=True
    )

    # Calculate monthly positive sentiment trend
    monthly_rows = (
        reviews
        .filter(review_date__isnull=False)
        .annotate(month=TruncMonth("review_date"))
        .values("month")
        .annotate(
            total=Count("id"),
            positive=Count(
                "id",
                filter=Q(sentiment="positive")
            )
        )
        .order_by("month")
    )

    monthly_trend = []

    for item in monthly_rows:
        positive_share = (
                                 item["positive"] / item["total"]
                         ) * 100

        monthly_trend.append({
            "month": item["month"].strftime("%b %Y"),
            "positive_share": round(positive_share, 1),
        })



    return render(request, "reviews/product_detail.html", {
        "product": product,
        "form": form,
        "reviews": reviews,
        "total_reviews": total_reviews,
        "sentiment_counts": sentiment_counts,
        "aspect_stats": aspect_stats,
        "top_issues": top_issues,
        "monthly_trend": monthly_trend,
    })

@login_required
@require_POST
def upload_reviews_csv(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id,
        owner=request.user
    )

    form = CSVUploadForm(request.POST, request.FILES)

    if not form.is_valid():
        for error in form.errors.values():
            messages.error(request, error.as_text())
        return redirect("product_detail", product_id=product.id)

    uploaded_file = form.cleaned_data["file"]

    try:
        content = uploaded_file.read().decode("utf-8-sig")

        reader = csv.DictReader(io.StringIO(content))

        if not reader.fieldnames:
            raise ValueError("The CSV file is empty.")

        reader.fieldnames = [
            name.strip() if name else ""
            for name in reader.fieldnames
        ]

        if "review_text" not in reader.fieldnames:
            raise ValueError(
                "CSV must contain a 'review_text' column."
            )

        rows = []

        for row in reader:

            if len(rows) >= 5000:
                raise ValueError(
                    "Maximum 5,000 reviews allowed per upload."
                )

            review_text = (row.get("review_text") or "").strip()

            if not review_text:
                raise ValueError(
                    f"Review text is blank at CSV row {reader.line_num}."
                )

            rating_value = (row.get("rating") or "").strip()

            rating = None

            if rating_value:
                try:
                    rating = int(rating_value)
                except ValueError:
                    raise ValueError(
                        f"Invalid rating at CSV row {reader.line_num}."
                    )

                if rating not in [1, 2, 3, 4, 5]:
                    raise ValueError(
                        f"Rating must be between 1 and 5 at CSV row {reader.line_num}."
                    )

            date_value = (row.get("date") or "").strip()

            review_date = None

            if date_value:
                try:
                    review_date = datetime.strptime(
                        date_value, "%Y-%m-%d"
                    ).date()
                except ValueError:
                    raise ValueError(
                        f"Invalid date at CSV row {reader.line_num}. Use YYYY-MM-DD."
                    )

            rows.append({
                "review_text": review_text,
                "rating": rating,
                "date": review_date,
            })

        if not rows:
            raise ValueError("The CSV contains no reviews.")

        save_reviews(product, rows)

        messages.success(
            request,
            f"Successfully imported {len(rows)} reviews!"
        )

    except (UnicodeDecodeError, csv.Error, ValueError) as error:
        messages.error(request, str(error))

    return redirect("product_detail", product_id=product.id)