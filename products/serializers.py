
from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = '__all__'


    def validate_name(self, value):
    
        if Product.objects.filter(name__iexact=value.strip()).exists():
            raise serializers.ValidationError("This product already exists.")

        return value