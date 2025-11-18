from django import template
import math
register=template.Library()


#logic of discount

@register.simple_tag
def discount_calculation(price,discount):
    if discount is None or discount is 0:
        return price
    sellprice=price
    sellprice=price-(price*discount/100) #100-(100*10/100)
    return math.floor(sellprice)