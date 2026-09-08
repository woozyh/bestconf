#!/usr/bin/python3.12.3


import socket
from selenium.webdriver.common.proxy import (
    Proxy,
    ProxyType,
)

class ConProxy(object):

    """
    ConProxy class to check proxy availability.
    """

    def __init__(self, proxy: str, pType: str, pVersion: int=5) -> None:
        """
        Initializing Proxy class.

        :param proxy: proxy address in host:port format.
        :param pType: type of proxy ['socks', 'http'].
        :param pVersion: proxy version for socks.
        :return:
        """

        if self.checkFromat(proxy):
            if self.checkConnection(proxy):
                self.proxy = self.buildProxy(proxy, pType, pVersion)
                
            else:
                self.proxy = None

    def checkFromat(self, proxy: str) -> bool:
        """
        Checking proxy format simply by length and delimiter of ':'.

        :param proxy: proxy address in host:port format.
        :return: True or False.
        """

        return True if ":" in proxy and len(proxy) > 8 else False

    def checkConnection(self, proxy: str) -> bool:
        """
        Cchecking proxy availability.

        :param proxy: proxy address in host:port format.
        :return: True or False.
        """

        try:
            host, port = proxy.split(":")
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, int(port)))

        except Exception:
            return False

        return True

    def buildProxy(self, proxy: str, pType: str, pVersion: int=5) -> Proxy:
        """
        Setting up proxy in selenium.

        :param proxy: proxy address in host:port format.
        :param pType: type of proxy ['socks', 'http'].
        :param pVersion: proxy version for socks.
        :return:
        """

        p = Proxy()
        p.proxy_type = ProxyType.MANUAL

        match pType:
            case "http":
                p.http_proxy = proxy

            case "socks":
                p.socks_proxy = proxy
                p.socks_version = pVersion

        return p
