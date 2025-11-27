"""
SSL Certificate Generator for City Police System
Generates self-signed SSL certificates for HTTPS access
"""

import os
import socket
from datetime import datetime, timedelta

def generate_ssl_certificate():
    """Generate self-signed SSL certificate using OpenSSL"""
    
    # Create certs directory if it doesn't exist
    cert_dir = "certs"
    if not os.path.exists(cert_dir):
        os.makedirs(cert_dir)
        print(f"Created directory: {cert_dir}")
    
    cert_file = os.path.join(cert_dir, "cert.pem")
    key_file = os.path.join(cert_dir, "key.pem")
    
    # Check if certificates already exist
    if os.path.exists(cert_file) and os.path.exists(key_file):
        print("\n" + "="*60)
        print("SSL certificates already exist!")
        print("="*60)
        print(f"Certificate: {cert_file}")
        print(f"Private Key: {key_file}")
        print("\nTo regenerate, delete these files and run this script again.")
        print("="*60)
        return cert_file, key_file
    
    # Get local IP address
    try:
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
    except:
        local_ip = "192.168.1.100"
    
    print("\n" + "="*60)
    print("GENERATING SSL CERTIFICATE")
    print("="*60)
    print(f"Hostname: {hostname}")
    print(f"Local IP: {local_ip}")
    print("="*60)
    
    # Try to use pyOpenSSL for certificate generation
    try:
        from OpenSSL import crypto
        
        # Create a key pair
        print("\n[1/4] Generating RSA key pair (2048 bits)...")
        k = crypto.PKey()
        k.generate_key(crypto.TYPE_RSA, 2048)
        
        # Create a self-signed cert
        print("[2/4] Creating self-signed certificate...")
        cert = crypto.X509()
        cert.get_subject().C = "NA"
        cert.get_subject().ST = "Khomas"
        cert.get_subject().L = "Windhoek"
        cert.get_subject().O = "City Police"
        cert.get_subject().OU = "IT Department"
        cert.get_subject().CN = local_ip
        
        # Add Subject Alternative Names for both hostname and IP
        cert.add_extensions([
            crypto.X509Extension(
                b"subjectAltName",
                False,
                f"DNS:localhost,DNS:{hostname},IP:{local_ip},IP:127.0.0.1".encode()
            ),
            crypto.X509Extension(b"basicConstraints", False, b"CA:FALSE"),
            crypto.X509Extension(b"keyUsage", False, b"digitalSignature,keyEncipherment"),
            crypto.X509Extension(b"extendedKeyUsage", False, b"serverAuth"),
        ])
        
        cert.set_serial_number(1000)
        cert.gmtime_adj_notBefore(0)
        cert.gmtime_adj_notAfter(365*24*60*60)  # Valid for 1 year
        cert.set_issuer(cert.get_subject())
        cert.set_pubkey(k)
        cert.sign(k, 'sha256')
        
        # Save certificate
        print("[3/4] Saving certificate...")
        with open(cert_file, "wb") as f:
            f.write(crypto.dump_certificate(crypto.FILETYPE_PEM, cert))
        
        # Save private key
        print("[4/4] Saving private key...")
        with open(key_file, "wb") as f:
            f.write(crypto.dump_privatekey(crypto.FILETYPE_PEM, k))
        
        print("\n" + "="*60)
        print("✓ SSL CERTIFICATE GENERATED SUCCESSFULLY!")
        print("="*60)
        print(f"Certificate: {cert_file}")
        print(f"Private Key: {key_file}")
        print(f"Valid for: 1 year")
        print(f"Common Name: {local_ip}")
        print(f"Subject Alt Names: localhost, {hostname}, {local_ip}, 127.0.0.1")
        print("="*60)
        
        return cert_file, key_file
        
    except ImportError:
        print("\n⚠ pyOpenSSL not installed. Installing required package...")
        print("\nPlease run: pip install pyopenssl")
        print("\nAlternatively, you can use OpenSSL command line:")
        print("\nRun this command in PowerShell or Command Prompt:")
        print("-" * 60)
        
        openssl_cmd = f'''openssl req -x509 -newkey rsa:2048 -nodes -keyout {key_file} -out {cert_file} -days 365 -subj "/C=NA/ST=Khomas/L=Windhoek/O=City Police/OU=IT Department/CN={local_ip}" -addext "subjectAltName=DNS:localhost,DNS:{hostname},IP:{local_ip},IP:127.0.0.1"'''
        
        print(openssl_cmd)
        print("-" * 60)
        print("\nNote: You need OpenSSL installed on your system.")
        print("Download from: https://slproweb.com/products/Win32OpenSSL.html")
        return None, None

if __name__ == "__main__":
    print("\n" + "="*60)
    print("CITY POLICE SYSTEM - SSL CERTIFICATE GENERATOR")
    print("="*60)
    
    cert_file, key_file = generate_ssl_certificate()
    
    if cert_file and key_file:
        print("\n✓ Setup complete! You can now run the server with HTTPS.")
        print("\nNext steps:")
        print("1. Run: python city_police_web.py")
        print("2. Access via: https://localhost:5000")
        print("3. Accept the security warning (self-signed certificate)")
        print("\n⚠ Browser Security Warning:")
        print("   Your browser will show a security warning because this is")
        print("   a self-signed certificate. This is normal and safe for")
        print("   local development and internal network use.")
        print("\n   To proceed:")
        print("   - Chrome/Edge: Click 'Advanced' → 'Proceed to localhost'")
        print("   - Firefox: Click 'Advanced' → 'Accept the Risk and Continue'")
    else:
        print("\n⚠ Certificate generation failed.")
        print("Please install pyopenssl: pip install pyopenssl")
    
    print("\n" + "="*60)
    input("\nPress Enter to exit...")
