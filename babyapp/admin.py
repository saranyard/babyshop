from django.contrib import admin

from django.contrib import admin
from .models import Category, Product, Cart, CartItem, Order, OrderItem


# ✅ Category Admin
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'is_active', 'created_at')
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ('name',)
    list_filter = ('is_active',)


# ✅ Product Admin
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'stock_quantity', 'is_active', 'created_at')
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ('name',)
    list_filter = ('is_active', 'category')


# ✅ Cart Item Inline (inside Cart)
class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


# ✅ Cart Admin
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at')
    inlines = [CartItemInline]


# ✅ Order Item Inline (inside Order)
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


# ✅ Order Admin
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'total', 'status', 'created_at')
    list_filter = ('status', 'payment_method')
    search_fields = ('order_number', 'user__username')
    inlines = [OrderItemInline]


# ❌ Optional (you can skip showing separately)
@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity')


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity')