import requests

from vpn_detector import check_vpn_connection


def test_vpn_connected_primary(mock_requests) -> None:
    mock_requests.add_response("<div>IPv4:203.127.132.144</div>")
    connected, ip, service = check_vpn_connection()
    assert connected is True
    assert ip == "203.127.132.144"
    assert service == "whatismyipaddress.com"


def test_vpn_disconnected_wrong_ip(mock_requests) -> None:
    mock_requests.add_response("<div>IPv4:1.2.3.4</div>")
    connected, ip, service = check_vpn_connection()
    assert connected is False
    assert ip == "1.2.3.4"
    assert service == "whatismyipaddress.com"


def test_vpn_fallback_to_ipify(mock_requests) -> None:
    mock_requests.add_response("", exc=requests.Timeout())
    mock_requests.add_response("203.127.132.144")
    connected, ip, service = check_vpn_connection()
    assert connected is True
    assert ip == "203.127.132.144"
    assert service == "api.ipify.org"
    assert len(mock_requests.calls) == 2


def test_vpn_all_services_fail(mock_requests) -> None:
    mock_requests.add_response("", exc=requests.Timeout())
    mock_requests.add_response("", exc=requests.RequestException("error"))
    mock_requests.add_response("", status_code=500)
    connected, ip, service = check_vpn_connection()
    assert connected is False
    assert ip == ""
    assert service == ""


def test_vpn_html_parsing(mock_requests) -> None:
    html = """
    <html><body>
    <span>City: Singapore</span>
    <span>IPv4 Address: 203.127.132.144</span>
    </body></html>
    """
    mock_requests.add_response(html)
    connected, ip, service = check_vpn_connection()
    assert connected is True
    assert ip == "203.127.132.144"
    assert service == "whatismyipaddress.com"


def test_vpn_malformed_html_no_ip(mock_requests) -> None:
    """Test handling of HTML response with no valid IP address."""
    html = "<html><body>No IP address here</body></html>"
    mock_requests.add_response(html)
    mock_requests.add_response("203.127.132.144")
    connected, ip, service = check_vpn_connection()
    assert connected is True
    assert ip == "203.127.132.144"
    assert service == "api.ipify.org"
    assert len(mock_requests.calls) == 2


def test_vpn_empty_response(mock_requests) -> None:
    """Test handling of completely empty response."""
    mock_requests.add_response("")
    mock_requests.add_response("203.127.132.144")
    connected, ip, service = check_vpn_connection()
    assert connected is True
    assert ip == "203.127.132.144"
    assert service == "api.ipify.org"
    assert len(mock_requests.calls) == 2
