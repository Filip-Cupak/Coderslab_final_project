from django.core.exceptions import ValidationError

#
# def validate_even(value):
#   if value % 2 != 0:
#     raise ValidationError("{} is not even!".format(value))


def validate_birth_year(value):
  if value > 2020 or value < 2005:
    raise ValidationError("{} is wrong year!".format(value))