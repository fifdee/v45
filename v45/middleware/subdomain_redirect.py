from django.http import HttpResponsePermanentRedirect

# class SubdomainRedirectMiddleware:
#     def __init__(self, get_response):
#         self.get_response = get_response
#
#     def __call__(self, request):
#         host = request.get_host()
#
#         # Extract subdomain and main domain (e.g., xyz.v45.org -> subdomain: xyz, domain: v45.org)
#         if host.endswith('.v45.org'):
#             subdomain = host.split('.')[0]
#             if subdomain not in ['www', 'v45']:  # Exclude main domain and www
#                 # Redirect to the main domain with the subdomain as a path
#                 target_url = f"https://v45.org/{subdomain}{request.path}"
#                 return HttpResponsePermanentRedirect(target_url)
#
#         return self.get_response(request)


class SubdomainPathRewriteMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        host = request.get_host()

        # Check if the host is a subdomain of v45.org
        if host.endswith('.v45.org'):
            subdomain = host.split('.')[0]

            # Exclude main domain and common subdomains like 'www'
            if subdomain not in ['www', 'v45']:
                # Rewrite the request path to include the subdomain
                if not request.session.get('bypass_rewrite', False):
                    request.path_info = f"/{subdomain}{request.path}"
                    request.session['bypass_rewrite'] = True

        return self.get_response(request)