# Validation limits
UNACCEPTABLE_PRICE = 0
INVALID_DESCRIPTION_LENGTH = 0
MAX_DESCRIPTION_LENGTH = 500

# Error messages
DEFAULT_AMOUNT_ERROR_MESSAGE = 'Amount must be greater than zero'
DEFAULT_DESCRIPTION_ERROR_MESSAGE = 'Description not must be empty'
DEFAULT_DESCRIPTION_MAX_LENGTH_ERROR_MESSAGE = f'Description not must be more {MAX_DESCRIPTION_LENGTH} symbols'
DEFAULT_PAYMENT_ALREADY_PROCESSED_ERROR = 'Payment already processed with status: {current_status}'
DEFAULT_PAYMENT_STATUS_TRANSITION_ERROR = 'Cannot transition from {current_status} to {target_status}'
DEFAULT_PAYMENT_API_KEY_ERROR = 'Api key is invalid'
