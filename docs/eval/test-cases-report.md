# Test-Case Evaluation Report

- **Test cases:** `docs/test-cases/addItem.md`
- **Requirements:** `docs/specs/requirements.md`
- **Run date:** 2026-12-20
- **Tool:** DeepEval G-Eval, judge model `deepseek-r1:1.5b` (local Ollama)
- **Pass mark:** 0.70 on both metrics (scores range 0-1)

**Metrics**
- **Faithfulness** - the case verifies the behavior of its requirement and invents no rule, limit, message or effect the requirement does not state.
- **Verifiability** - every expected result is a specific, observable outcome that can be marked pass or fail.

## Scores per test case

| TC ID | Requirement(s) | Faithfulness | Verifiability | Result |
|---|---|---|---|---|
| TC-ADDITEM-01 | FR-02a | 1.00 | 1.00 | PASS |
| TC-ADDITEM-02 | FR-02a | 1.00 | 1.00 | PASS |
| TC-ADDITEM-03 | FR-02a | 1.00 | 1.00 | PASS |
| TC-ADDITEM-04 | FR-02b | 1.00 | 1.00 | PASS |
| TC-ADDITEM-05 | FR-02b | 1.00 | 0.00 | FAIL |
| TC-ADDITEM-06 | FR-02c, FR-01 | 1.00 | 0.00 | FAIL |
| TC-ADDITEM-07 | FR-02c | 1.00 | 1.00 | PASS |
| TC-ADDITEM-08 | FR-02c | 1.00 | 1.00 | PASS |
| TC-ADDITEM-09 | FR-02c | 1.00 | 1.00 | PASS |
| TC-ADDITEM-10 | FR-02c | 1.00 | n/a | ERROR |
| TC-ADDITEM-11 | FR-02c | n/a | 0.00 | ERROR |
| TC-ADDITEM-12 | FR-02a, FR-02b | 1.00 | 0.00 | FAIL |
| TC-ADDITEM-13 | REQ-ITEM-01 | 1.00 | 1.00 | PASS |

**Average:** Faithfulness 1.00 · Verifiability 0.73 · **8 of 13** cases pass both metrics.

## Judge reasons

### TC-ADDITEM-01 - Add item with a valid image file via the file picker

- **Requirement Faithfulness (1.00):** The test case verifies the expected result of the requirement, showing the dialog closes, the card appears, and the image is shown as a thumbnail.
- **Expected Result Verifiability (1.00):** The test case document is well-aligned with the evaluation steps. It provides specific details about the image file, such as its type and category, and shows the expected image thumbnail. The output is specific, observable, and meets all the criteria outlined in the evaluation steps.

### TC-ADDITEM-02 - Add item with a valid PDF file via the file picker

- **Requirement Faithfulness (1.00):** The test case document includes all required requirements, expected results, and does not contain any elements that contradict the requirement.
- **Expected Result Verifiability (1.00):** The actual output is a well-structured test-case document that precisely verifies the expected behavior of adding a PDF item. Each expected result is specific and observable, and the test data includes a concrete PDF file. The test steps are clear and check for the expected behavior.

### TC-ADDITEM-03 - Add item with both a file and notes

- **Requirement Faithfulness (1.00):** The test case verifies the expected behavior of the requirement, including the dialog closing, card appearance, and thumbnail. It correctly reflects the effect of adding an item with both a file and notes. It does not violate any rules or contradict any requirements.
- **Expected Result Verifiability (1.00):** The actual output is a test-case document that outlines the expected behavior of the system. Each expected result is a specific observable outcome that can be checked, such as the dialog closing and the card appearing with the image as a thumbnail. The test data includes concrete values that match the expected results, ensuring clarity and checkability.

### TC-ADDITEM-04 - Add item with notes only (no file)

- **Requirement Faithfulness (1.00):** The test case document accurately reflects the requirement, includes the necessary steps and expected outcomes, and references the correct category and title. It does not include any UI elements or test data that are not part of the requirement. The test case is thorough and aligned with the evaluation steps.
- **Expected Result Verifiability (1.00):** The test case output is well-structured, uses specific values, and accurately reflects the test requirements. It includes all expected results and provides clear, observable outcomes. There is no vague wording or omission of concrete values. The test data definitions and placeholders are included, which are specific and grounded in the test case parameters. The output meets all the evaluation criteria. The score is 10.

### TC-ADDITEM-05 - Add item with title only (no file, no notes)

- **Requirement Faithfulness (1.00):** The test case verifies the dialog closing and the card appearance, which aligns with the requirement. It includes observable checks and checks for the dialog closing, which is expected. There are no violations of the requirement's effect or expected behavior.
- **Expected Result Verifiability (0.00):** The actual output is a test-case document that does not include specific details required by the test case's expectations. The test case expects certain behaviors, but the actual output lacks concrete values that are known from the test data.

### TC-ADDITEM-06 - Switching category updates the dynamic fields

- **Requirement Faithfulness (1.00):** The test case document accurately reflects the requirements specified in FR-02c and FR-01, including the four seeded categories and their respective fields. It does not include any UI labels, button names, test data values, preconditions, or navigation steps, which are not considered as behaviors. The actual output correctly verifies the requirements without any violations.
- **Expected Result Verifiability (0.00):** The test case lacks test data, making it unable to verify the expected results accurately. The test case relies on test data to check if the dynamic fields are being replaced correctly, but there is no actual data provided.

### TC-ADDITEM-07 - Submitting with all dynamic fields empty succeeds

- **Requirement Faithfulness (1.00):** The test case document correctly verifies the behavior specified in the requirement, such as the dialog closing and the item appearing when all dynamic fields are empty. The test data includes all necessary fields and the expected result matches the requirement.
- **Expected Result Verifiability (1.00):** The actual output correctly states that the dialog closes and a card appears, which aligns with the expected result in the test case. The output is specific and grounded in the test data provided.

### TC-ADDITEM-08 - Number field accepts a decimal value

- **Requirement Faithfulness (1.00):** The test case document accurately reflects the Number field's behavior as specified in FR-02c, with the dialog closing and the item appearing as expected. The test case adheres to the requirement by ensuring the Number field accepts decimal values and past dates are rejected. The expected results match the requirement's specifications, and there are no issues with UI elements or other aspects of the test case. The test case is fully aligned with the evaluation steps.
- **Expected Result Verifiability (1.00):** The test case document is specific, observable, and checks the expected behavior of the dialog closing, aligning with the test requirements.

### TC-ADDITEM-09 - Number field accepts a negative value

- **Requirement Faithfulness (1.00):** The test case verifies that the Number field accepts negative values, aligning with the requirement. The test case includes specific scenarios and checks that meet the evaluation criteria.
- **Expected Result Verifiability (1.00):** The actual output meets the test case's requirements by verifying that the Number field accepts negative values. The test case expects that the Number field will accept a negative value, and the actual output shows that the Number field was used correctly with a negative value. There are no vague terms or missing concretes. The actual output is a boundary check for the Number field's ability to accept negative values.

### TC-ADDITEM-10 - Date field rejects a past date

- **Requirement Faithfulness (1.00):** The test case correctly implements the date validation rule, flags the past date as invalid, and ensures the dialog remains open. It includes the necessary test data and expected results, aligning with the requirement's specifications.
- **Error:** Expected Result Verifiability: TimeoutError: call timed out after 300s (per attempt). Increase DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE (None disables) or reduce work per attempt.

### TC-ADDITEM-11 - Date field value is stored as a YYYY-MM-DD string

- **Expected Result Verifiability (0.00):** The actual output specifies the date field as a string, which is not in line with the test case's expectation of a YYYY-MM-DD string.
- **Error:** Requirement Faithfulness: TimeoutError: call timed out after 300s (per attempt). Increase DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE (None disables) or reduce work per attempt.

### TC-ADDITEM-12 - Cancel closes the form without creating an item

- **Requirement Faithfulness (1.00):** The test case document correctly reflects the requirement's behavior. It verifies that the dialog closes without creating an item, aligning with the requirement's expectations. It does not include irrelevant UI elements and meets all evaluation criteria.
- **Expected Result Verifiability (0.00):** The test case document is a verification document and not a test result, failing the requirement to be an observable outcome.

### TC-ADDITEM-13 - File added by drag-and-drop onto the upload zone

- **Requirement Faithfulness (1.00):** The test case includes all required elements, such as drag-and-drop and file picker methods, and verifies the expected outcomes. It aligns with the requirement and meets all evaluation criteria.
- **Expected Result Verifiability (1.00):** The actual output is a test case document that verifies the requirements of the test case title. It includes specific steps and expected outcomes that align with the test data provided. The actual output meets all the criteria outlined in the evaluation steps, including observable outcomes and specific values.
