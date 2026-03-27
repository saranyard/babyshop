from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.utils.text import slugify
import uuid
from django.utils.timezone import now

# Category Model 
class Category(models.Model):
    name = models.CharField(max_length=255,unique=True)
    description = models.TextField(blank=True,null=True)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)

    parent = models.ForeignKey('self', on_delete=models.CASCADE,  related_name='children', blank=True,null=True)

    is_active = models.BooleanField(default=True) 

    slug=models.SlugField(unique=True, blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)


    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) + "-" + str(uuid.uuid4())[:8]
        super().save(*args, **kwargs)

   
    def __str__(self):
        if self.parent:
            return f"└─ {self.name}"
        return self.name
    



# Product Model 
class Product(models.Model):
    AGE_GROUP_CHOICES = [
        ('0-3m', '0-3 Months'),
        ('3-6m', '3-6 Months'),
        ('6-12m', '6-12 Months'),
        ('1-2y', '1-2 Years'),
        ('2-3y', '2-3 Years'),
        ('3-4y', '3-4 Years'),
        ('4-5y', '4-5 Years'),
        ('5y+', '5+ Years'),
    ]
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])

    stock_quantity = models.IntegerField(validators=[MinValueValidator(0)], default=0)
     
    age_group = models.CharField(
        max_length=10,
        choices=AGE_GROUP_CHOICES,
        blank=True,
        help_text="Target age group for the product"
    )

    image = models.ImageField(upload_to='products/')
    image_2 = models.ImageField(upload_to='products/', blank=True, null=True)
    image_3 = models.ImageField(upload_to='products/', blank=True, null=True)

    
    rating = models.FloatField( default=0,validators=[MinValueValidator(0), MaxValueValidator(5)])
    review_count = models.IntegerField(default=0)
    
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) + "-" + str(uuid.uuid4())[:8]
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    


# Cart Model 
class Cart(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='cart'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    
    def __str__(self):
        return f"Cart of {self.user.username}"

    def get_cart_total(self):
        """Calculate total price of all items in cart"""
        return sum(item.get_item_total() for item in self.items.all())

    def get_cart_count(self):
        """Get total number of items in cart"""
        return sum(item.quantity for item in self.items.all())

    def get_items_count(self):
        """Get number of unique products in cart"""
        return self.items.count()




# Cart Item Model 
class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='cart_items'
    )
    quantity = models.IntegerField(
        validators=[MinValueValidator(1)],
        default=1
    )

    age_group = models.CharField(max_length=100, blank=True, null=True)  # e.g., "0-12M"
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

   
    def __str__(self):
        return f"{self.product.name} (Qty: {self.quantity}) - Cart: {self.cart.user.username}"

    def get_item_total(self):
        """Calculate total price for this cart item"""
        return self.product.price * self.quantity
    





# Order Model    
class Order(models.Model):
    STATUS_CHOICES = [
    ('pending', 'Pending'),
    ('confirmed', 'Confirmed'),
    ('shipped', 'Shipped'),
    ('delivered', 'Delivered'),
    ('cancelled', 'Cancelled'),
]

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    PAYMENT_METHOD_CHOICES = [
        ('online', 'Online Payment (UPI, Cards, Wallet, Net Banking)'),
        ('cod', 'Cash on Delivery'),
    ]

    # Order Identification
    order_number = models.CharField(max_length=100, unique=True, editable=False)
    
    # Contact (From Checkout Form)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    email = models.EmailField()  # Email for order updates
    newsletter_opt_in = models.BooleanField(
        default=False,
        help_text="Send me order updates, news and offers on Email and WhatsApp"
    )
    
    # Delivery Address (From Checkout Form)
    country_region = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    phone_number = models.CharField(max_length=15)
    save_address_for_future = models.BooleanField(default=False)
    
    # Payment Method (From Checkout Form)
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHOD_CHOICES)
    
    # Order Totals (From Order Summary)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    flat_rate = models.DecimalField(max_digits=10, decimal_places=2, default=99)  # Shipping
    tax = models.DecimalField(max_digits=10, decimal_places=2,default=0)  # Includes CGST, SGST
    total = models.DecimalField(max_digits=10, decimal_places=2)
    
    
    # Payment Tracking
    razorpay_payment_id = models.CharField(max_length=200, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.order_number:
            # Example: ORD20260322-ABC123
            date_str = now().strftime("%Y%m%d")
            random_str = uuid.uuid4().hex[:6].upper()
            self.order_number = f"ORD{date_str}-{random_str}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order {self.order_number} by {self.user.username}"





# Order Item Model 
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)  # Price at time of order
    

    age_group = models.CharField(max_length=10, blank=True, null=True)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"        