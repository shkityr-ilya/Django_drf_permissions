from django.contrib.auth.models import User
from rest_framework import serializers, status

from advertisements.models import Advertisement
from rest_framework.exceptions import ValidationError


class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name',
                  'last_name',)


class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""

    creator = UserSerializer(
        read_only=True,
    )

    class Meta:
        model = Advertisement
        fields = ('id', 'title', 'description', 'creator',
                  'status', 'created_at',)

    def create(self, validated_data):
        """Метод для создания"""

        # Простановка значения поля создатель по-умолчанию.
        # Текущий пользователь является создателем объявления
        # изменить или переопределить его через API нельзя.
        # обратите внимание на `context` – он выставляется автоматически
        # через методы ViewSet.
        # само поле при этом объявляется как `read_only=True`
        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def validate(self, data):
        user = self.context['request'].user
        status_being_set = data.get('status', getattr(self.instance, 'status', None))

        if status_being_set == "OPEN":
            current_ad_id = self.instance.id if self.instance else None
            open_ads_count = Advertisement.objects.filter(
                creator=user,
                status="OPEN"
            ).exclude(id=current_ad_id).count()
            if open_ads_count >= 10:
                raise ValidationError({'status': 'Превышен лимит открытых объявлений'})
        return data
