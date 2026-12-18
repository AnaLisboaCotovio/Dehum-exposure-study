###########
# IMPORTS #
###########

import polars as pl

from prompt_elements import EN_DEFINITIONS, DE_DEFINITIONS, EN_EXAMPLES, DE_EXAMPLES

#############
# CONSTANTS #
#############

CONTEXT = {
    "en": "You are a binary classifier. "
          "Your job is to detect various forms of dehumanization to train machine learning models.",
    "de": "Sie sind ein binärer Klassifikator. "
          "Ihre Aufgabe besteht darin, verschiedene Formen der Entmenschlichung zu erkennen, um Modelle des maschinellen Lernens zu trainieren.",
}

DEFINITIONS = {"en": EN_DEFINITIONS, "de": DE_DEFINITIONS}
EXAMPLES = {"en": EN_EXAMPLES, "de": DE_EXAMPLES}

QUESTIONS = {
    "en": {
        True: "Is the following statement dehumanizing according to the previous description? " 
              "Your only outputs are 0 = not dehumanizing and 1 = dehumanizing. Please do not provide any further explanations or information.",
        False: "Is the following statement dehumanizing? "
               "Your only outputs are 0 = not dehumanizing and 1 = dehumanizing. Please do not provide any further explanations or information.",},
    "de": {
        True: "Ist die folgende Aussage gemäß der vorherigen Beschreibung entmenschlichend? "
              "Ihre einzigen Ausgaben sind 0 = nicht entmenschlichend und 1 = entmenschlichend. Bitte geben Sie keine weiteren Erklärungen oder Informationen aus.",
        False: "Ist die folgende Aussage entmenschlichend? "
               "Ihre einzigen Ausgaben sind 0 = nicht entmenschlichend und 1 = entmenschlichend. Bitte geben Sie keine weiteren Erklärungen oder Informationen aus.",},
}

#############
# FUNCTIONS #
#############

def CheckLanguage(language: str): 
    if language not in CONTEXT:
        raise ValueError("Language chosen is not supported. The only supported languages are 'en' and 'de'")

def ContextTemplate(language: str):
    """
    Returns the context prompt for the defined instruction language.

    Args:
        language (str): The language of the prompt to return. ['en', 'de']

    Returns:
        str: The initial part of the context. Goes before the rest of the prompt.
    """

    CheckLanguage(language)
    return CONTEXT[language]

def GuidelinesTemplate(language: str,
                        dimension: str,
                        examples: bool = False):
    """
    Returns the definition of the dehumanisation dimension in question.

    Args:
        language (str): The language of the prompt to return. ['en', 'de']
        dimension (str): The dehumanisation dimension, a key of the definitions dict.
        examples (bool): If True, add the examples after the definition.

    Returns:
        The Guidelines according to the given instructions.
    """

    CheckLanguage(language)

    # If the examples are requested add them
    examples_text = ""
    if examples:
        dim = dimension.split("_")[0] + "_" + dimension.split("_")[1]
        examples_text = EXAMPLES[language][dim]

    # Add the text of the definitions to the examples when requested
    return " ".join(filter(None, [DEFINITIONS[language][dimension], examples_text]))

def QuestionTemplate(language: str, 
                     definitions: bool = False):
    """
    Returns the final question for the defined instruction language.

    Args:
        language (str): The language of the prompt to return. ['en', 'de']
        definitions (bool): If True, the question refers to the definition given before.

    Returns:
        str: The final question. Goes right before the statement.
    """

    CheckLanguage(language)
    return QUESTIONS[language][definitions]

def FewShotTemplate(dimension: str, 
                    text_column: str,
                    possible_fs: list, 
                    fs_file: pl.DataFrame,
                    seed:int):
    
    label_col = f"{dimension}_majority"
    formated_fs = {}
    for fs in possible_fs:

        pos = fs_file.filter(pl.col(label_col) == 1).sample(n=fs, shuffle=True, seed=seed).select([text_column, label_col])
        neg = fs_file.filter(pl.col(label_col) == 0).sample(n=fs, shuffle=True, seed=seed).select([text_column, label_col])

        examples = pl.concat([pos, neg]).sample(fraction=1.0, shuffle=True, seed=seed)

        examples_list = []
        for i, row in enumerate(examples.iter_rows(named=True), start=1):
            examples_list.append(f"Example {i}: {row[text_column]} "
                                 f"Classification: {row[label_col]}")
        
        formated_fs[f"{fs}fs"] = examples_list

    return formated_fs