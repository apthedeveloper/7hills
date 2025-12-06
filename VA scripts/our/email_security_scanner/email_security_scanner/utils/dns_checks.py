import dns.resolver

def check_spf(domain):
    """Check SPF record"""
    try:
        answers = dns.resolver.resolve(domain, "TXT")
        for rdata in answers:
            txt_record = rdata.to_text()
            if "v=spf1" in txt_record:
                return txt_record, "Valid"
        return "❌ No SPF record found", "High Risk"
    except:
        return "❌ Error retrieving SPF record!", "High Risk"

def check_dkim(domain):
    """Check DKIM record"""
    selector = "default._domainkey"
    try:
        answers = dns.resolver.resolve(f"{selector}.{domain}", "TXT")
        return answers[0].to_text(), "Enabled"
    except:
        return "❌ No DKIM record found", "Disabled"

def check_dmarc(domain):
    """Check DMARC record"""
    try:
        answers = dns.resolver.resolve(f"_dmarc.{domain}", "TXT")
        return answers[0].to_text(), "Quarantine"
    except:
        return "❌ No DMARC record found", "None"

def check_mx_records(domain):
    """Check MX records"""
    try:
        answers = dns.resolver.resolve(domain, "MX")
        return [str(r.exchange) for r in answers], "Valid"
    except:
        return ["❌ No MX records found"], "Invalid"

def check_tls_version(domain):
    """Dummy TLS check (Replace with actual implementation)"""
    return "TLS 1.3", "Secure"
