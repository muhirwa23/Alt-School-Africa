class BusinessLogicError(Exception):
    """
    Exception raised when a business rule is violated.
    This should be caught by the API layer and converted to HTTP 400.
    """
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)