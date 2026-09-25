#!/usr/bin/python3.12.3

from time                                 import sleep
from .findElement                          import FindElement
from selenium.webdriver.support.ui        import WebDriverWait
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver                   import (
    Chrome,
    Firefox,
)


class Login(object):

    def __init__(self, username: str, password: str) -> None:
        """
        Initializing login class.

        :param username: user identifier.
        :param password: password of user.
        :return:
        """

        try:
            if len(username) > 4 and len(password) > 7:
                self.username: str = username
                self.password: str = password

                self.findElement = FindElement()

        except Exception as er:
            print(f"Error while login on username and password {username}-{password}.")

    def submitUsername(self, driver: WebDriverWait) -> bool:
        """
        Submitting username, usually just by pressing submit button.

        :param driver: currently running driver.
        :return: True or False.
        """

        try:

            if self.findElement.findUsernameForum(driver, _id="username"):
                self.findElement.currentElement.send_keys(self.username)

                if self.findElement.findSubmitButton(driver, _type="submit"):
                    self.findElement.currentElement.click()

                    return True

                else:
                    raise Exception("Error while finding submit button to press.")
            else:
                raise Exception("Error while finding username input forum.")

        except Exception as er:
            return False

    def submitPassword(self, driver: WebDriverWait) -> bool:
        """
        Submitting password, usually just by pressing submit button.

        :param driver: currently running driver.
        :return: True or False.
        """

        try:

            if self.findElement.findPasswordForum(driver, _id="password"):
                self.findElement.currentElement.send_keys(self.password)

                if self.findElement.findSubmitButton(driver, _type="submit"):
                    self.findElement.currentElement.click()

                    sleep(10)
                    return True

                else:
                    raise Exception("Error while finding submit button to press.")
            else:
                raise Exception("Error while finding password input forum.")

        except Exception as er:
            print(er)

            return False
