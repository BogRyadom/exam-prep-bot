"""
Keyboard layouts: inline buttons and keyboard builders.
"""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def get_exam_selection_keyboard() -> InlineKeyboardMarkup:
    """
    Get keyboard for exam selection during onboarding.
    
    Returns:
        InlineKeyboardMarkup with exam options
    """
    keyboard = [
        [InlineKeyboardButton("SSC", callback_data="exam_ssc")],
        [InlineKeyboardButton("IBPS", callback_data="exam_ibps")],
        [InlineKeyboardButton("RRB", callback_data="exam_rrb")]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_quiz_answer_keyboard() -> InlineKeyboardMarkup:
    """
    Get keyboard for quiz answer selection.
    
    Returns:
        InlineKeyboardMarkup with A, B, C, D options
    """
    keyboard = [
        [
            InlineKeyboardButton("A", callback_data="answer_a"),
            InlineKeyboardButton("B", callback_data="answer_b")
        ],
        [
            InlineKeyboardButton("C", callback_data="answer_c"),
            InlineKeyboardButton("D", callback_data="answer_d")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_current_affairs_answer_keyboard() -> InlineKeyboardMarkup:
    """
    Get keyboard for current affairs answer selection.
    
    Returns:
        InlineKeyboardMarkup with A, B, C, D options
    """
    keyboard = [
        [
            InlineKeyboardButton("A", callback_data="ca_answer_a"),
            InlineKeyboardButton("B", callback_data="ca_answer_b")
        ],
        [
            InlineKeyboardButton("C", callback_data="ca_answer_c"),
            InlineKeyboardButton("D", callback_data="ca_answer_d")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """
    Get keyboard for main menu navigation.
    
    Returns:
        InlineKeyboardMarkup with main commands
    """
    keyboard = [
        [InlineKeyboardButton("📚 Quiz", callback_data="menu_quiz")],
        [InlineKeyboardButton("📸 Doubt Solver", callback_data="menu_doubt")],
        [InlineKeyboardButton("📰 Current Affairs", callback_data="menu_ca")],
        [InlineKeyboardButton("📊 Stats", callback_data="menu_stats")]
    ]
    return InlineKeyboardMarkup(keyboard)


def get_continue_keyboard() -> InlineKeyboardMarkup:
    """
    Get keyboard for continuing to next action.
    
    Returns:
        InlineKeyboardMarkup with continue button
    """
    keyboard = [
        [InlineKeyboardButton("➡️ Next", callback_data="next_action")]
    ]
    return InlineKeyboardMarkup(keyboard)
