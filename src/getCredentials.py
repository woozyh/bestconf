#!/usr/bin/python3.12.3


from time               import sleep
from .findElement        import FindElement
from selenium.webdriver import (
    Chrome,
    Firefox,
)


class GetCredentials(object):

    """
    Getting user credentialas from protonvpn.
    """

    def __init__(self,) -> None:
        """
        Initializing GetCredentials class.

        :param:
        :return:
        """

        try:
            self.username: str = ""
            self.password: str = ""

            self.findElement: FindElement = FindElement()

        except Exception as er:
            print(er)

    def findCredentials(self, driver: Firefox | Chrome) -> bool:
        """
        Finding credentials -> username, password.

        :param driver: driver which currently running.
        :return: True or False.
        """

        try:

            if self.findElement.showCredentials(driver, "Show"):
                sleep(1)
                self.findElement.currentElement.click()
                sleep(2)
                
                if self.findElement.findCredentials(driver, "code"):
                
                    if self.findUsername():
                        if self.findPassword():
                        
                            return True

                        else:
                            raise Exception("Error while finding password from credentials.")
                    else:
                        raise Exception("Error while finding username from credentials.")
                else:
                    raise Exception("Error while finding credentials maybe the tagName is wrong.")
            else:
                raise Exception("Error while showing credentials.")

        except Exception as er:
            print(er)
            return False

    def findUsername(self,) -> bool:
        """
        Finding usernames from selected tags, username
        is in first tag.

        :param:
        :return: True or False.
        """

        try:
            self.username = self.findElement.currentElement[0].text

            return True

        except Exception as er:
            print(er)
            return False

    def findPassword(self,) -> bool:
        """
        Finding password from selected tags, password
        is in second tag.

        :param:
        :return: True or False.
        """

        try:
            self.password = self.findElement.currentElement[1].text
        
            return True

        except Exception as er:
            print(er)
            return False

