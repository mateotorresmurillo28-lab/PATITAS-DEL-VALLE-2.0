def cart_summary(request):
    items = request.session.get("carrito", {})
    return {"cart_count": sum(int(v.get("cantidad", 0)) for v in items.values())}
