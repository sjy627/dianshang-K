from django import template

register = template.Library()

@register.filter
def dictsum(dict_list, key):
    """计算字典列表中指定键的总和"""
    return sum(item.get(key, 0) for item in dict_list)

@register.filter
def div(value, arg):
    """除法运算"""
    try:
        return float(value) / float(arg)
    except (ValueError, ZeroDivisionError):
        return 0

@register.filter
def mul(value, arg):
    """乘法运算"""
    try:
        return float(value) * float(arg)
    except ValueError:
        return 0
