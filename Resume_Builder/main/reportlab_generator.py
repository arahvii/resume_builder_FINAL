from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

# Custom Style setup
styles = getSampleStyleSheet()

# 1. Modify the existing Heading1 style for the Name
styles['Heading1'].fontSize = 18
styles['Heading1'].spaceAfter = 12
styles['Heading1'].alignment = 0 # Left alignment
styles['Heading1'].fontName = 'Helvetica-Bold'

# 2. Add new styles based on standard 'Normal' style
styles.add(ParagraphStyle(name='Heading2_Section', 
                          parent=styles['Normal'],
                          fontSize=14, 
                          spaceBefore=8, 
                          spaceAfter=6, 
                          fontName='Helvetica-Bold', 
                          leftIndent=0))

styles.add(ParagraphStyle(name='BodyText_Small',
                          parent=styles['Normal'],
                          fontSize=10, 
                          spaceAfter=4))

styles.add(ParagraphStyle(name='JobTitle_Bold', 
                          parent=styles['Normal'],
                          fontSize=10, 
                          spaceAfter=0, 
                          fontName='Helvetica-Bold'))

styles.add(ParagraphStyle(name='JobDetail_Italic',
                          parent=styles['Normal'],
                          fontSize=9, 
                          spaceAfter=8,
                          fontName='Helvetica')) # Use standard font

styles.add(ParagraphStyle(name='Bullet_Point',
                          parent=styles['Normal'],
                          fontSize=9, 
                          leftIndent=18, 
                          bulletIndent=10, 
                          spaceBefore=0, 
                          spaceAfter=1))


def create_resume_pdf(data):
    """
    Generates a PDF resume using ReportLab based on structured data.
    
    Args:
        data (dict): A dictionary containing PersonalInfo and related objects.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, 
                            leftMargin=0.75*inch, rightMargin=0.75*inch,
                            topMargin=0.75*inch, bottomMargin=0.75*inch)
    story = []

    p_info = data['personal_info']

    # 1. HEADER SECTION (Name, Contact, Photo)
    
    # Contact Details (Formatted for Table)
    contact_data = [
        # Using the modified 'BodyText_Small' style
        [Paragraph(f"<font size=10>{p_info.email}</font>", styles['BodyText_Small'])],
        [Paragraph(f"<font size=10>{p_info.phone}</font>", styles['BodyText_Small'])],
        [Paragraph(f"<font size=10>LinkedIn: <a href='{p_info.linkedin}'>{p_info.linkedin}</a></font>", styles['BodyText_Small'])] if p_info.linkedin else [''],
        [Paragraph(f"<font size=10>GitHub: <a href='{p_info.github}'>{p_info.github}</a></font>", styles['BodyText_Small'])] if p_info.github else [''],
    ]
    contact_table = Table(contact_data, colWidths=[4.5*inch])
    contact_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
    ]))

    # Main Header Table (Name, Contact, Photo)
    header_data = [
        [
            Paragraph(p_info.name.upper(), styles['Heading1']), # Using modified Heading1
            contact_table, 
            Image(p_info.photo.path, width=0.8*inch, height=0.8*inch) if p_info.photo and p_info.photo.name else ''
        ]
    ]

    # Handle case where photo might not exist but the field is present
    photo_width = 0
    if p_info.photo and p_info.photo.name:
        photo_width = 1.0*inch
        name_width = 2.5*inch
        contact_width = 3.5*inch
    else:
        photo_width = 0.01*inch # Keep it tiny if no photo
        name_width = 3.0*inch
        contact_width = 4.0*inch
        
    header_table = Table(header_data, colWidths=[name_width, contact_width, photo_width])
    header_table.setStyle(TableStyle([
        ('SPAN', (0,0), (0,0),), # Name spans one cell width
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ALIGN', (2,0), (2,0), 'RIGHT'), # Align photo right
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
    ]))
    
    story.append(header_table)
    story.append(Spacer(1, 0.05*inch))
    
    # 2. SUMMARY
    story.append(Paragraph("SUMMARY", styles['Heading2_Section']))
    story.append(Paragraph(p_info.summary, styles['BodyText_Small']))
    story.append(Spacer(1, 0.1*inch))
    
    # 3. EXPERIENCE
    if data['experiences']:
        story.append(Paragraph("EXPERIENCE", styles['Heading2_Section']))
        for exp in data['experiences']:
            # Title, Company, Dates on one line (table)
            exp_header_data = [
                [
                    Paragraph(f"{exp.title}", styles['JobTitle_Bold']), 
                    Paragraph(f"{exp.company}", styles['JobDetail_Italic']),
                    Paragraph(f"{exp.start_date.strftime('%Y/%m')} - {exp.end_date.strftime('%Y/%m') if exp.end_date else 'Present'}", styles['JobDetail_Italic'])
                ]
            ]
            exp_header = Table(exp_header_data, colWidths=[2.5*inch, 2.5*inch, 2*inch])
            exp_header.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('LEFTPADDING', (0,0), (-1,-1), 0),
                ('BOTTOMPADDING', (0,0), (-1,-1), 0),
                ('ALIGN', (2,0), (2,0), 'RIGHT')
            ]))
            story.append(exp_header)
            
            # Description (as bullet points)
            for point in exp.description.split('\n'):
                if point.strip():
                    story.append(Paragraph(f'\u2022 {point.strip()}', styles['Bullet_Point']))
            story.append(Spacer(1, 0.1*inch)) # Space after each experience

    # 4. EDUCATION
    if data['educations']:
        story.append(Paragraph("EDUCATION", styles['Heading2_Section']))
        for edu in data['educations']:
            # Degree, Institution, Dates on one line (table)
            edu_header_data = [
                [
                    Paragraph(f"{edu.degree} in {edu.major}" if edu.major else edu.degree, styles['JobTitle_Bold']), 
                    Paragraph(f"{edu.institution}", styles['JobDetail_Italic']),
                    Paragraph(f"{edu.start_date.strftime('%Y/%m')} - {edu.end_date.strftime('%Y/%m') if edu.end_date else 'Present'}", styles['JobDetail_Italic'])
                ]
            ]
            edu_header = Table(edu_header_data, colWidths=[3.5*inch, 2*inch, 1.5*inch])
            edu_header.setStyle(TableStyle([
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('LEFTPADDING', (0,0), (-1,-1), 0),
                ('BOTTOMPADDING', (0,0), (-1,-1), 0),
                ('ALIGN', (2,0), (2,0), 'RIGHT')
            ]))
            story.append(edu_header)
            
            if edu.gpa:
                 story.append(Paragraph(f"GPA: {edu.gpa}", styles['BodyText_Small']))
            story.append(Spacer(1, 0.1*inch))

    # 5. SKILLS
    if data['skills']:
        story.append(Paragraph("SKILLS", styles['Heading2_Section']))
        
        # Group skills by their category
        skill_groups = {}
        for skill in data['skills']:
            if skill.group not in skill_groups:
                skill_groups[skill.group] = []
            skill_groups[skill.group].append(skill.name)
            
        skill_data = []
        for group, names in skill_groups.items():
            skill_line = f"<b>{group}:</b> {', '.join(names)}"
            skill_data.append([Paragraph(skill_line, styles['BodyText_Small'])])
            
        skill_table = Table(skill_data, colWidths=[7*inch])
        skill_table.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('LEFTPADDING', (0,0), (-1,-1), 0),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ]))
        story.append(skill_table)
        
    doc.build(story)
    
    # Get the value of the BytesIO buffer and return it
    pdf = buffer.getvalue()
    buffer.close()
    return pdf