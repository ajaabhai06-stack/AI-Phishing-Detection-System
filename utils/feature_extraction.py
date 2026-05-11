import re
import tldextract


def extract_features(url):
    features = []

    # URL Length
    features.append(len(url))

    # Number of dots
    features.append(url.count('.'))

    # Number of hyphens
    features.append(url.count('-'))

    # Presence of @
    features.append(url.count('@'))

    # HTTPS present
    features.append(1 if 'https' in url else 0)

    # Digits count
    features.append(sum(c.isdigit() for c in url))

    # Special characters
    features.append(len(re.findall(r'[?=&%]', url)))

    # Subdomain length
    ext = tldextract.extract(url)
    features.append(len(ext.subdomain))

    return features