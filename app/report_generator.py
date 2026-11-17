from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart
from datetime import datetime
from typing import Dict, List
import io

class ReportGenerator:
    """Generate PDF reports using ReportLab"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12
        ))
    
    def generate_match_report(self, match_data: Dict, output_path: str = None) -> bytes:
        """Generate comprehensive match report"""
        # Create PDF buffer
        if output_path:
            doc = SimpleDocTemplate(output_path, pagesize=letter)
        else:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
        
        # Container for elements
        elements = []
        
        # Title
        title = Paragraph("Career Match Report", self.styles['CustomTitle'])
        elements.append(title)
        elements.append(Spacer(1, 0.2*inch))
        
        # Date
        date_text = f"Generated on: {datetime.now().strftime('%B %d, %Y')}"
        elements.append(Paragraph(date_text, self.styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Match Summary Section
        elements.append(Paragraph("Match Summary", self.styles['SectionHeader']))
        
        summary_data = [
            ['Job Title:', match_data.get('job_title', 'N/A')],
            ['Candidate:', match_data.get('candidate_name', 'N/A')],
            ['Overall Match Score:', f"{match_data.get('final_score', 0):.1f}%"],
            ['Match Date:', match_data.get('match_date', 'N/A')]
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 4*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Score Breakdown Section
        elements.append(Paragraph("Score Breakdown", self.styles['SectionHeader']))
        
        explanation = match_data.get('explanation', {})
        scores = explanation.get('scores', {})
        
        score_data = [
            ['Category', 'Score', 'Weight'],
            ['Skills Match', f"{scores.get('skill_score', 0):.1f}%", '50%'],
            ['Experience Match', f"{scores.get('experience_score', 0):.1f}%", '20%'],
            ['Education Match', f"{scores.get('education_score', 0):.1f}%", '15%'],
            ['Certifications', f"{match_data.get('certification_score', 0)*100:.1f}%", '15%']
        ]
        
        score_table = Table(score_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
        score_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')])
        ]))
        
        elements.append(score_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Skills Analysis Section
        elements.append(Paragraph("Skills Analysis", self.styles['SectionHeader']))
        
        matched_skills = match_data.get('matched_skills', [])
        missing_skills = match_data.get('missing_skills', [])
        
        skills_text = f"<b>Matched Skills ({len(matched_skills)}):</b><br/>"
        if matched_skills:
            skills_text += ", ".join(matched_skills[:15])
            if len(matched_skills) > 15:
                skills_text += f" ... and {len(matched_skills) - 15} more"
        else:
            skills_text += "None"
        
        skills_text += "<br/><br/><b>Missing Skills ({}):</b><br/>".format(len(missing_skills))
        if missing_skills:
            skills_text += ", ".join(missing_skills[:15])
            if len(missing_skills) > 15:
                skills_text += f" ... and {len(missing_skills) - 15} more"
        else:
            skills_text += "None"
        
        elements.append(Paragraph(skills_text, self.styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Experience & Education Section
        elements.append(Paragraph("Experience & Education", self.styles['SectionHeader']))
        
        exp_edu_text = f"<b>Experience:</b><br/>"
        exp_edu_text += f"Candidate: {explanation.get('candidate_experience', 0)} years<br/>"
        exp_edu_text += f"Required: {explanation.get('required_experience', 0)} years<br/>"
        
        exp_gap = explanation.get('experience_gap_years', 0)
        if exp_gap > 0:
            exp_edu_text += f"<font color='red'>Gap: {exp_gap} years</font><br/>"
        else:
            exp_edu_text += f"<font color='green'>Requirement met ✓</font><br/>"
        
        exp_edu_text += f"<br/><b>Education:</b><br/>"
        exp_edu_text += f"Candidate: {explanation.get('candidate_education', 'N/A')}<br/>"
        exp_edu_text += f"Required: {explanation.get('required_education', 'N/A')}<br/>"
        
        elements.append(Paragraph(exp_edu_text, self.styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Recommendations Section
        elements.append(Paragraph("Recommendations", self.styles['SectionHeader']))
        
        recommendations = self._generate_recommendations(match_data)
        for rec in recommendations:
            elements.append(Paragraph(f"• {rec}", self.styles['Normal']))
            elements.append(Spacer(1, 0.1*inch))
        
        # Build PDF
        doc.build(elements)
        
        if output_path:
            return None
        else:
            buffer.seek(0)
            return buffer.getvalue()
    
    def _generate_recommendations(self, match_data: Dict) -> List[str]:
        """Generate personalized recommendations"""
        recommendations = []
        
        explanation = match_data.get('explanation', {})
        missing_skills = match_data.get('missing_skills', [])
        exp_gap = explanation.get('experience_gap_years', 0)
        
        # Skill recommendations
        if missing_skills:
            top_missing = missing_skills[:3]
            recommendations.append(
                f"Consider gaining experience in: {', '.join(top_missing)}"
            )
        
        # Experience recommendations
        if exp_gap > 0:
            recommendations.append(
                f"Gain {exp_gap:.1f} more years of relevant experience to meet requirements"
            )
        
        # Education recommendations
        edu_gap = explanation.get('education_gap', 0)
        if edu_gap > 0:
            recommendations.append(
                "Consider pursuing higher education to meet job requirements"
            )
        
        # General recommendations
        final_score = match_data.get('final_score', 0)
        if final_score < 50:
            recommendations.append(
                "This position may be challenging. Consider roles that better match your current profile."
            )
        elif final_score < 75:
            recommendations.append(
                "You're a good candidate. Focus on highlighting your matched skills in your application."
            )
        else:
            recommendations.append(
                "Excellent match! You're highly qualified for this position."
            )
        
        return recommendations
    
    def generate_candidate_summary(self, candidate_data: Dict, matches: List[Dict], 
                                   output_path: str = None) -> bytes:
        """Generate candidate summary report with all matches"""
        if output_path:
            doc = SimpleDocTemplate(output_path, pagesize=letter)
        else:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter)
        
        elements = []
        
        # Title
        title = Paragraph("Candidate Profile Summary", self.styles['CustomTitle'])
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        # Candidate Info
        elements.append(Paragraph("Candidate Information", self.styles['SectionHeader']))
        
        info_data = [
            ['Name:', candidate_data.get('name', 'N/A')],
            ['Email:', candidate_data.get('email', 'N/A')],
            ['Experience:', f"{candidate_data.get('experience_years', 0)} years"],
            ['Education:', candidate_data.get('education_level', 'N/A')],
            ['Total Matches:', str(len(matches))]
        ]
        
        info_table = Table(info_data, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12)
        ]))
        
        elements.append(info_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Top Matches
        elements.append(Paragraph("Top Job Matches", self.styles['SectionHeader']))
        
        if matches:
            match_data = [['Rank', 'Job Title', 'Match Score', 'Status']]
            for idx, match in enumerate(matches[:10], 1):
                match_data.append([
                    str(idx),
                    match.get('job_title', 'N/A')[:30],
                    f"{match.get('final_score', 0):.1f}%",
                    'Excellent' if match.get('final_score', 0) >= 75 else 'Good' if match.get('final_score', 0) >= 50 else 'Fair'
                ])
            
            match_table = Table(match_data, colWidths=[0.7*inch, 2.5*inch, 1.3*inch, 1*inch])
            match_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')])
            ]))
            
            elements.append(match_table)
        else:
            elements.append(Paragraph("No matches found.", self.styles['Normal']))
        
        # Build PDF
        doc.build(elements)
        
        if output_path:
            return None
        else:
            buffer.seek(0)
            return buffer.getvalue()
