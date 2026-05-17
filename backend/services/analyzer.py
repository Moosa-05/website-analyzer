class DeterministicAnalyzer:
    def __init__(self, data: dict):
        self.data = data
        self.confidence = self.data.get('confidence_score', 100)
        self.is_low_confidence = self.confidence < 40
        self.is_critical_failure = self.confidence < 20
        self.is_medium_confidence = self.confidence < 70
        self.blocked_detected = self.data.get('blocked_detected', False)

    def analyze(self):
        seo = self._calculate_seo()
        accessibility = self._calculate_accessibility()
        security = self._calculate_security()
        performance = self._calculate_performance()
        content = self._calculate_content()
        mobile = self._calculate_mobile()
        
        # Apply score caps based on confidence
        if self.is_critical_failure:
            seo = min(seo, 10)
            accessibility = min(accessibility, 10)
            security = min(security, 30)
            performance = min(performance, 20)
            content = min(content, 5)
            mobile = min(mobile, 30)
        elif self.is_low_confidence:
            seo = min(seo, 40)
            accessibility = min(accessibility, 40)
            security = min(security, 50)
            performance = min(performance, 45)
            content = min(content, 35)
            mobile = min(mobile, 50)
        elif self.is_medium_confidence:
            seo = min(seo, 65)
            accessibility = min(accessibility, 65)
            security = min(security, 70)
            performance = min(performance, 70)
            content = min(content, 60)
            mobile = min(mobile, 70)
            
        # Hard limits on empty DOM
        words = self.data.get('word_count', 0)
        if words == 0 or self.blocked_detected:
             seo = min(seo, 10)
             accessibility = min(accessibility, 10)
             security = min(security, 30)
             performance = min(performance, 20)
             content = min(content, 5)
             mobile = min(mobile, 30)
             
        overall = int((seo + accessibility + security + performance + content + mobile) / 6)
        if self.is_low_confidence:
            overall = min(overall, 45)
        if self.is_critical_failure:
            overall = min(overall, 15)

        return {
            "overall": overall,
            "seo": seo,
            "accessibility": accessibility,
            "security": security,
            "performance": performance,
            "content": content,
            "mobile": mobile,
            "low_confidence_analysis": self.is_low_confidence,
            "critical_failure": self.is_critical_failure,
            "blocked_detected": self.blocked_detected,
            "confidence_score": self.confidence,
            "telemetry": {
                "browser_engine": self.data.get('browser_engine', 'unknown'),
                "hydration_completed": self.data.get('hydration_completed', False),
                "rendered_dom_size": self.data.get('dom_size', 0),
                "extraction_duration": self.data.get('extraction_duration', 0),
                "extracted_word_count": words,
                "confidence_score": self.confidence,
                "block_detection_result": self.data.get('block_reason', 'None'),
                "retry_count": self.data.get('retries', 0),
                "js_execution_status": self.data.get('js_execution_status', 'unknown')
            }
        }

    def _calculate_seo(self):
        score = 100
        site_type = self.data.get('site_type', 'unknown')
        
        title = self.data.get('title')
        if not title: 
            score -= 25
        elif len(title) < 10 or len(title) > 70:
            score -= 10 # Title too short/long
            
        if not self.data.get('meta_description'): 
            score -= 20
            
        if not self.data.get('canonical'): 
            score -= 10
            
        h1_tags = self.data.get('headings', {}).get('h1', [])
        if not h1_tags: 
            score -= 15
        elif len(h1_tags) > 1:
            score -= 5 # Multiple H1s is a slight deduction
            
        # Ecommerce heavily relies on schema
        if not self.data.get('has_schema'): 
            if site_type == 'ecommerce':
                score -= 25
            elif site_type not in ['auth_wall', 'ai_app', 'protected_saas_application', 'cloudflare_protected']:
                score -= 10
                
        if site_type in ['auth_wall', 'ai_app', 'protected_saas_application', 'cloudflare_protected']:
            score = 100
                
        return max(0, score)

    def _calculate_accessibility(self):
        score = 100
        images_count = self.data.get('images_count', 0)
        missing_alt = self.data.get('images_missing_alt', 0)
        
        if images_count > 0:
            penalty = (missing_alt / images_count) * 50
            score -= penalty
            
        semantic_count = sum(self.data.get('semantic_tags_count', {}).values())
        if semantic_count < 3:
            score -= 20
            
        return max(0, int(score))

    def _calculate_security(self):
        score = 100
        if not self.data.get('is_https'): score -= 50
        
        headers = self.data.get('security_headers', {})
        if not headers.get('strict-transport-security'): score -= 15
        if not headers.get('content-security-policy'): score -= 15
        if not headers.get('x-frame-options'): score -= 10
        
        return max(0, score)

    def _calculate_performance(self):
        score = 100
        scripts = self.data.get('scripts_count', 0)
        css = self.data.get('css_count', 0)
        
        if scripts > 30: score -= 25
        elif scripts > 15: score -= 10
        
        if css > 15: score -= 10
        
        images_count = self.data.get('images_count', 0)
        lazy_loaded = self.data.get('images_lazy_loaded', 0)
        
        if images_count > 5:
            lazy_ratio = lazy_loaded / images_count
            if lazy_ratio < 0.5:
                score -= 15
            
        return max(0, int(score))

    def _calculate_content(self):
        score = 100
        words = self.data.get('word_count', 0)
        site_type = self.data.get('site_type', 'unknown')
        
        if site_type == 'blog':
            if words < 600: score -= 30
            elif words < 1000: score -= 10
        elif site_type == 'ecommerce':
            if words < 50: score -= 30
        elif site_type in ['auth_wall', 'ai_app', 'protected_saas_application', 'cloudflare_protected']:
            if words < 10: score -= 20
        else:
            if words < 200: score -= 30
            elif words < 400: score -= 10
        
        h2_tags = self.data.get('headings', {}).get('h2', [])
        if not h2_tags and words > 300: 
            score -= 15
            
        if self.data.get('internal_links_count', 0) < 2 and site_type not in ['auth_wall', 'ai_app', 'protected_saas_application', 'cloudflare_protected']: 
            score -= 15
            
        return max(0, score)

    def _calculate_mobile(self):
        score = 100
        if not self.data.get('has_viewport'): score -= 50
        return max(0, score)

    def get_local_recommendations(self):
        # If low confidence or blocked, suppress fake SEO/Accessibility claims
        if self.is_low_confidence or self.blocked_detected:
             return {
                "strengths": ["Site successfully responded to connection."] if not self.blocked_detected else [],
                "weaknesses": ["Extraction was blocked or failed. Content is missing."] if self.blocked_detected else ["Insufficient data extracted."],
                "drawbacks": ["Unable to provide a detailed analysis due to low extraction confidence or bot protection."],
                "improvements": ["Disable bot protection (e.g. Cloudflare JS Challenge) temporarily for auditing.", "Ensure the site can be rendered completely in standard viewports without immediate CAPTCHAs."],
                "seo_recommendations": [],
                "ux_recommendations": [],
                "content_quality_analysis": "Partial Analysis: Content was unable to be securely fetched and extracted.",
                "credibility_insights": f"Analysis halted due to: {self.data.get('block_reason', 'Low Data Confidence')}"
            }
             
        recs = []
        if not self.data.get('title'): recs.append("Add a <title> tag to your page. None was found.")
        if not self.data.get('meta_description'): recs.append("Add a meta description for better SEO since it is currently missing.")
        
        images_missing_alt = self.data.get('images_missing_alt', 0)
        if images_missing_alt > 0: recs.append(f"Add alt attributes to the {images_missing_alt} image(s) missing them for accessibility.")
        
        if not self.data.get('is_https'): recs.append("Migrate to HTTPS; the site is currently using HTTP, which is insecure.")
        if not self.data.get('has_viewport'): recs.append("Add a mobile viewport meta tag. It is missing and affects mobile responsiveness.")
        
        word_count = self.data.get('word_count', 0)
        if word_count < 300: recs.append(f"Increase content length. The page only has {word_count} words, which is below the 300-word minimum for good SEO.")

        if self.data.get('scripts_count', 0) > 20: recs.append(f"Reduce the number of scripts ({self.data.get('scripts_count')} found) to improve page loading speed.")
        
        strengths = []
        if self.data.get('is_https'): strengths.append("Site is securely using HTTPS.")
        if self.data.get('has_viewport'): strengths.append("Mobile viewport tag is present.")
        if word_count >= 300: strengths.append(f"Content length is sufficient ({word_count} words).")
        if not strengths: strengths.append("No major strengths detected based on available metrics.")

        weaknesses = []
        if not self.data.get('title'): weaknesses.append("Missing page title.")
        if not self.data.get('meta_description'): weaknesses.append("Missing meta description.")
        if word_count < 300: weaknesses.append(f"Thin content ({word_count} words).")
        if not weaknesses: weaknesses.append("No critical weaknesses detected.")

        return {
            "strengths": strengths,
            "weaknesses": weaknesses,
            "drawbacks": ["Falling behind on modern web standards if weaknesses are not addressed."],
            "improvements": recs,
            "seo_recommendations": [r for r in recs if "SEO" in r or "title" in r or "content length" in r],
            "ux_recommendations": [r for r in recs if "mobile" in r or "accessibility" in r or "loading speed" in r],
            "content_quality_analysis": f"Content length is {word_count} words. " + ("Sufficient." if word_count >= 300 else "Too short and requires expansion."),
            "credibility_insights": f"Site is {'secure (HTTPS)' if self.data.get('is_https') else 'insecure (HTTP)'}. Security headers are {'present' if self.data.get('security_headers') else 'missing'}."
        }
