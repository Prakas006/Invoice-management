from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.http import HttpResponse, JsonResponse
from django.core.mail import EmailMessage
from django.conf import settings
from django.contrib import messages
from .models import Bill, Product
from decimal import Decimal
import io
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def index(request):
    search_query = request.GET.get('search', '')
    selected_product = None
    products = []
    
    if search_query:
        # Search for products matching the query
        products = Product.objects.filter(name__icontains=search_query)
        if products.count() == 1:
            selected_product = products.first()
        
        # Return JSON for AJAX requests
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            products_data = [
                {
                    'id': p.id,
                    'name': p.name,
                    'unit_price': str(p.unit_price),
                    'shop_address': p.shop_address
                }
                for p in products
            ]
            return JsonResponse({'products': products_data})
    
    if request.method == 'POST':
        try:
            import json
            from .models import BillItem
            
            # Get cart data
            cart_data = request.POST.get('cart_data', '[]')
            cart = json.loads(cart_data)
            
            if not cart:
                messages.error(request, 'Cart is empty! Please add products first.')
                return redirect('billing:index')
            
            email = request.POST.get('email', '')
            customer_name = request.POST.get('customer_name', '')
            shop_address = request.POST.get('shop_address', '')
            
            # Get discount info
            discount_percent = Decimal(request.POST.get('discount_percent', '0'))
            discount_amount = Decimal(request.POST.get('discount_amount', '0'))
            subtotal_amount = Decimal(request.POST.get('subtotal_amount', '0'))
            
            # Calculate total from cart
            subtotal = Decimal('0')
            for item in cart:
                item_total = Decimal(str(item['price'])) * int(item['quantity'])
                subtotal += item_total
            
            subtotal = subtotal.quantize(Decimal('0.01'))
            
            # Calculate final total after discount
            final_total = subtotal - discount_amount
            final_total = final_total.quantize(Decimal('0.01'))
            
            # Create bill (keeping old fields for backwards compatibility)
            first_item = cart[0]
            bill = Bill.objects.create(
                product_name=first_item['name'],  # First product as reference
                unit_price=Decimal(str(first_item['price'])),
                quantity=first_item['quantity'],
                subtotal=subtotal,
                discount_percent=discount_percent,
                discount_amount=discount_amount,
                total=final_total,  # Final total after discount
                shop_address=shop_address,
                customer_name=customer_name,
                email=email,
            )
            
            # Create BillItem entries for each cart item
            for item in cart:
                BillItem.objects.create(
                    bill=bill,
                    product_name=item['name'],
                    unit_price=Decimal(str(item['price'])),
                    quantity=int(item['quantity']),
                    subtotal=(Decimal(str(item['price'])) * int(item['quantity'])).quantize(Decimal('0.01'))
                )
            
            # Success message (email will be sent from detail page)
            messages.success(request, f'Bill created successfully! You can send it via email from the bill detail page.')
            
            return redirect('billing:detail', pk=bill.pk)
            
        except ValueError as e:
            messages.error(request, f'Invalid input: {str(e)}')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'billing/index.html', {
        'search_query': search_query,
        'products': products,
        'selected_product': selected_product,
        'all_products': Product.objects.all(),
    })



def bill_detail(request, pk):
    bill = get_object_or_404(Bill, pk=pk)
    email_status = None
    
    # Always generate fresh PDF
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.units import inch
    
    pdf_filename = f"bill-{bill.pk}.pdf"
    pdf_dir = os.path.join("billing", "static", "billing", "pdfs")
    os.makedirs(pdf_dir, exist_ok=True)
    pdf_path = os.path.join(pdf_dir, pdf_filename)
    
    # Create the PDF document
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )
    
    # Styles
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name='CustomTitle',
        parent=styles['Title'],
        fontSize=24,
        spaceAfter=30,
        textColor=colors.HexColor('#1a237e')
    ))
    styles.add(ParagraphStyle(
        name='ShopInfo',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#455a64'),
        spaceAfter=20
    ))
    
    # Content elements
    elements = []
    
    # Header with Company Info
    elements.append(Paragraph(getattr(settings, 'COMPANY_NAME', 'Invoice'), styles['CustomTitle']))
    
    # Company Address (replace newlines with <br/> for Paragraph)
    company_address = getattr(settings, 'COMPANY_ADDRESS', '').replace('\n', '<br/>')
    elements.append(Paragraph(company_address, styles['ShopInfo']))
    elements.append(Spacer(1, 20))
    
    # Greeting for customer
    if bill.customer_name:
        greeting_style = ParagraphStyle(
            name='Greeting',
            parent=styles['Normal'],
            fontSize=14,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=20,
            fontName='Helvetica-Bold'
        )
        greeting_text = f"Dear {bill.customer_name},"
        elements.append(Paragraph(greeting_text, greeting_style))
    
    # Bill Info Table
    bill_info = [
        ['Invoice #:', str(bill.pk)],
        ['Date:', bill.created_at.strftime('%Y-%m-%d %H:%M:%S')],
    ]
    if bill.customer_name:
        bill_info.append(['Customer Name:', bill.customer_name])
    bill_info.append(['Customer Email:', bill.email or 'Not provided'])
    
    t = Table(bill_info, colWidths=[120, 280])
    t.setStyle(TableStyle([
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#455a64')),
        ('FONT', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 20))
    
    # Items Table - Show all items from BillItem
    items_data = [['Item', 'Unit Price', 'Quantity', 'Subtotal']]
    
    # Check if bill has items (new multi-item system)
    if bill.items.exists():
        for item in bill.items.all():
            items_data.append([
                item.product_name,
                f"Rs. {item.unit_price}",
                str(item.quantity),
                f"Rs. {item.subtotal}"
            ])
    else:
        # Fallback for old single-item bills
        items_data.append([
            bill.product_name,
            f"Rs. {bill.unit_price}",
            str(bill.quantity),
            f"Rs. {bill.total}"
        ])
    
    # Add subtotal, discount, and final total rows to the items table
    items_data.append(['', '', 'Subtotal:', f"Rs. {bill.subtotal if bill.subtotal else bill.total}"])
    
    if bill.discount_percent and bill.discount_percent > 0:
        items_data.append(['', '', f'Discount ({bill.discount_percent}%):', f"-Rs. {bill.discount_amount}"])
    
    items_data.append(['', '', 'Final Amount to Pay:', f"Rs. {bill.total}"])
    
    items_table = Table(items_data, colWidths=[200, 100, 100, 100])
    
    # Calculate row indices for styling
    header_row = 0
    data_start = 1
    if bill.items.exists():
        data_end = bill.items.count()
    else:
        data_end = 1
    subtotal_row = data_end + 1
    final_row = -1
    
    items_table.setStyle(TableStyle([
        # Header styling
        ('BACKGROUND', (0, header_row), (-1, header_row), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (0, header_row), (-1, header_row), colors.whitesmoke),
        ('FONTNAME', (0, header_row), (-1, header_row), 'Helvetica-Bold'),
        ('FONTSIZE', (0, header_row), (-1, header_row), 12),
        ('BOTTOMPADDING', (0, header_row), (-1, header_row), 12),
        
        # Data rows styling
        ('TEXTCOLOR', (0, data_start), (-1, data_end), colors.HexColor('#455a64')),
        ('FONTNAME', (0, data_start), (-1, data_end), 'Helvetica'),
        ('FONTSIZE', (0, data_start), (-1, data_end), 10),
        ('TOPPADDING', (0, data_start), (-1, data_end), 12),
        ('BOTTOMPADDING', (0, data_start), (-1, data_end), 12),
        
        # Summary rows styling (subtotal, discount, final)
        ('TEXTCOLOR', (0, subtotal_row), (-1, -2), colors.HexColor('#455a64')),
        ('FONTNAME', (0, subtotal_row), (-1, -2), 'Helvetica'),
        ('FONTSIZE', (0, subtotal_row), (-1, -2), 10),
        ('ALIGN', (2, subtotal_row), (-1, -1), 'RIGHT'),
        ('TOPPADDING', (0, subtotal_row), (-1, -1), 8),
        ('BOTTOMPADDING', (0, subtotal_row), (-1, -1), 8),
        
        # Final total row styling
        ('BACKGROUND', (0, final_row), (-1, final_row), colors.HexColor('#e8f5e9')),
        ('TEXTCOLOR', (0, final_row), (-1, final_row), colors.HexColor('#1a237e')),
        ('FONTNAME', (0, final_row), (-1, final_row), 'Helvetica-Bold'),
        ('FONTSIZE', (0, final_row), (-1, final_row), 12),
        ('TOPPADDING', (0, final_row), (-1, final_row), 12),
        ('BOTTOMPADDING', (0, final_row), (-1, final_row), 12),
        
        # General styling
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, data_end), 1, colors.HexColor('#dddddd')),
        ('LINEABOVE', (0, subtotal_row), (-1, subtotal_row), 2, colors.HexColor('#999999')),
        ('LINEABOVE', (0, final_row), (-1, final_row), 2, colors.HexColor('#1a237e')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(items_table)
    elements.append(Spacer(1, 30))
    footer_text = "Thank you for your Shopping!"
    elements.append(Paragraph(footer_text, styles['ShopInfo']))
    
    # Slogan
    elements.append(Spacer(1, 10))
    slogan_style = ParagraphStyle(
        name='Slogan',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#1a237e'),
        alignment=1,  # Center alignment
        fontName='Helvetica-Oblique'
    )
    slogan_text = '"Quality Products, Trusted Service"'
    elements.append(Paragraph(slogan_text, slogan_style))
    
    # Visit Again
    elements.append(Spacer(1, 15))
    visit_again_style = ParagraphStyle(
        name='VisitAgain',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#059669'),
        alignment=1,  # Center alignment
        fontName='Helvetica-Bold'
    )
    visit_again_text = 'Visit Again!'
    elements.append(Paragraph(visit_again_text, visit_again_style))
    
    # Build the PDF
    doc.build(elements)
    
    # PDF is already saved by SimpleDocTemplate
    
    # Get the static URL for the PDF
    static_pdf_url = f"/static/billing/pdfs/{pdf_filename}"
    pdf_url = request.build_absolute_uri(static_pdf_url)
    
    # Handle email sending
    if bill.email and request.GET.get('send_email') == 'true':
        try:
            # Build items text for email
            if bill.items.exists():
                items_text = '\n'.join([
                    f"- {item.product_name}: Rs. {item.unit_price} x {item.quantity} = Rs. {item.subtotal}"
                    for item in bill.items.all()
                ])
            else:
                # Fallback for old bills
                items_text = f"- {bill.product_name}: Rs. {bill.unit_price} x {bill.quantity} = Rs. {bill.total}"
            
            # Create email
            email = EmailMessage(
                subject=f'Your Bill #{bill.pk}',
                body=f'''Dear Customer,

Please find attached your bill details:

Items:
{items_text}

Total: Rs. {bill.total}

Shop: {bill.shop_address}
Date: {bill.created_at.strftime('%Y-%m-%d %H:%M:%S')}

Thank you for your business!
''',
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[bill.email],
            )
            
            # Attach PDF
            pdf_path = os.path.join(pdf_dir, pdf_filename)
            with open(pdf_path, 'rb') as pdf:
                email.attach(pdf_filename, pdf.read(), 'application/pdf')
            
            # Send email with detailed error handling
            try:
                print(f"Attempting to send email to {bill.email} using {settings.EMAIL_HOST_USER}")
                email.send(fail_silently=False)
                print(f"Email sent successfully to {bill.email}")
                return JsonResponse({'success': True, 'message': f'Bill sent successfully to {bill.email}!'})
            except Exception as e:
                error_msg = f"Error sending email: {str(e)}"
                print(error_msg)
                print(f"SMTP Settings: HOST={settings.EMAIL_HOST}, PORT={settings.EMAIL_PORT}, USER={settings.EMAIL_HOST_USER}")
                return JsonResponse({'success': False, 'message': error_msg})
            
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})

    return render(request, 'billing/detail.html', {
        'bill': bill,
        'pdf_url': pdf_url,
        'email_status': email_status
    })


def bill_pdf(request, pk):
    bill = get_object_or_404(Bill, pk=pk)
    
    # Create PDF in memory first
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    margin = 40
    y = height - margin

    # Title
    p.setFont('Helvetica-Bold', 16)
    p.drawString(margin, y, f"Bill #{bill.pk}")
    y -= 30

    # Content
    p.setFont('Helvetica', 12)
    p.drawString(margin, y, f"Product: {bill.product_name}")
    y -= 18
    p.drawString(margin, y, f"Unit price: {bill.unit_price}")
    y -= 18
    p.drawString(margin, y, f"Quantity: {bill.quantity}")
    y -= 18
    p.drawString(margin, y, f"Total: {bill.total}")
    y -= 18
    p.drawString(margin, y, f"Shop: {bill.shop_address}")
    y -= 18
    p.drawString(margin, y, f"Email: {bill.email or 'Not provided'}")
    y -= 18
    p.drawString(margin, y, f"Date: {bill.created_at.strftime('%Y-%m-%d %H:%M:%S')}")

    # Save PDF
    p.showPage()
    p.save()
    
    # Get the PDF content
    pdf_content = buffer.getvalue()
    buffer.close()
    
    # Save to static directory
    pdf_filename = f"bill-{bill.pk}.pdf"
    pdf_path = f"billing/static/billing/pdfs/{pdf_filename}"
    with open(pdf_path, 'wb') as f:
        f.write(pdf_content)
    
    # Return PDF as response
    response = HttpResponse(pdf_content, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{pdf_filename}"'
    return response


def bill_list(request):
    bills = Bill.objects.order_by('-created_at')[:100]
    
    # Calculate grand total of all bills
    grand_total = sum(bill.total for bill in bills)
    
    return render(request, 'billing/list.html', {
        'bills': bills,
        'grand_total': grand_total
    })


def bill_delete(request, pk):
    """Delete a bill"""
    if request.method == 'POST':
        bill = get_object_or_404(Bill, pk=pk)
        bill.delete()
        return JsonResponse({'success': True, 'message': 'Bill deleted successfully'})
    return JsonResponse({'success': False, 'message': 'Invalid request method'})


def product_list(request):
    """List all products with add/edit/delete options"""
    products = Product.objects.all()
    return render(request, 'billing/products.html', {'products': products})


def product_add(request):
    """Add a new product"""
    
    if request.method == 'POST':
        try:
            name = request.POST.get('name')
            unit_price = Decimal(request.POST.get('unit_price'))
            
            # Use default company address from settings
            shop_address = getattr(settings, 'COMPANY_ADDRESS', 'Default Address')
            
            Product.objects.create(
                name=name,
                unit_price=unit_price,
                shop_address=shop_address
            )
            messages.success(request, f'Product "{name}" added successfully!')
            return redirect('billing:products')
        except Exception as e:
            messages.error(request, f'Error adding product: {str(e)}')
    
    return render(request, 'billing/product_add.html')


def product_edit(request, pk):
    """Edit an existing product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        try:
            product.name = request.POST.get('name')
            product.unit_price = Decimal(request.POST.get('unit_price'))
            product.save()
            
            messages.success(request, f'Product "{product.name}" updated successfully!')
            return redirect('billing:products')
        except Exception as e:
            messages.error(request, f'Error updating product: {str(e)}')
    
    return render(request, 'billing/product_edit.html', {'product': product})


def product_delete(request, pk):
    """Delete a product"""
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=pk)
        product.delete()
        return JsonResponse({'success': True, 'message': 'Product deleted successfully'})
    return JsonResponse({'success': False, 'message': 'Invalid request method'})


def test_email(request):
    """Test email configuration"""
    try:
        from django.core.mail import send_mail
        
        send_mail(
            'Test Email from Billing System',
            'This is a test email to verify email configuration is working.',
            settings.EMAIL_HOST_USER,
            [settings.EMAIL_HOST_USER],
            fail_silently=False,
        )
        return HttpResponse(f'Test email sent successfully to {settings.EMAIL_HOST_USER}')
    except Exception as e:
        return HttpResponse(f'Error sending test email: {str(e)}', status=500)
