from pydantic import BaseModel
from openai import OpenAI
import os
import re
from dotenv import load_dotenv
from datetime import date

load_dotenv()


# Load the API key from the environment variable
api_key = os.getenv("OPENAI_API_KEY", "dummy_key_for_local_testing")

# client = OpenAI()

client = OpenAI(api_key=api_key)


# Define the response model using Pydantic
class ProductDetails(BaseModel):
    name: str
    brand: str
    pack_size: str
    mfg_date: str
    exp_date: str
    mrp: str


def checkExpiryStatus(exp_date_str: str) -> str:
    """
    Check the expiry status of the product based on the expiry date string.
    Supports ISO (YYYY-MM-DD) and common local formats (DD/MM/YYYY).
    """
    if not exp_date_str or exp_date_str == "N/A":
        return "N/A"
        
    try:
        # Try ISO first
        exp_date = None
        try:
            exp_date = date.fromisoformat(exp_date_str)
        except:
            # Fallback for common local formats: DD/MM/YYYY or DD-MM-YYYY
            parts = re.split(r'[/-]', exp_date_str)
            if len(parts) == 3:
                # Assume DD/MM/YYYY or MM/YYYY depending on length
                if len(parts[2]) == 4: # Year is at the end
                    day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
                    exp_date = date(year, month, day)
                elif len(parts[0]) == 4: # Year is at the start
                    year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
                    exp_date = date(year, month, day)
            elif len(parts) == 2:
                # Assume MM/YYYY, set day to 1
                month, year = int(parts[0]), int(parts[1])
                exp_date = date(year, month, 1)

        if exp_date:
            current_date = date.today()
            if exp_date < current_date:
                return "Expired"
            else:
                return "Not Expired"
    except Exception as e:
        print(f"Date Parsing Error for '{exp_date_str}': {e}")
        
    return "N/A"


def local_date_parser(text):
    """
    Fallback regex parser to find dates and MRP in text when OpenAI fails.
    """
    import re
    
    details = {
        "name": "Local OCR Result",
        "brand": "Detected Locally",
        "pack_size": "N/A",
        "mfg_date": "N/A",
        "exp_date": "N/A",
        "mrp": "N/A",
        "status": "N/A"
    }
    
    # Clean text to uppercase for easier matching
    text_upper = text.upper()
    
    # 1. Smart targeted search for prefixes
    # EasyOCR might miss a digit (e.g., 12/2026 -> 2/2026), so \d{1,2} handles 1 or 2 digits
    date_regex = r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}[/-]\d{2,4}|\d{1,2}\s*[A-Z]{3}\s*\d{2,4})'
    
    mfg_match = re.search(r'MFG.*?' + date_regex, text_upper)
    exp_match = re.search(r'EXP.*?' + date_regex, text_upper)
    mrp_match = re.search(r'MRP.*?(\d+(?:\.\d+)?)', text_upper)
    
    if mfg_match: details["mfg_date"] = mfg_match.group(1)
    if exp_match: details["exp_date"] = exp_match.group(1)
    if mrp_match: details["mrp"] = "Rs. " + mrp_match.group(1)
    
    # 2. Fallback: If no prefixes found, or one is missing, grab all dates
    all_dates = re.findall(date_regex, text_upper)
    
    # If explicit EXP was missed, but we found multiple dates, assume the second date is EXP
    if details["exp_date"] == "N/A" and len(all_dates) >= 2:
        # Find the first date that isn't the MFG date
        for d in all_dates:
            if d != details["mfg_date"]:
                details["exp_date"] = d
                break
                
    # Complete fallback if both were totally missed
    if details["mfg_date"] == "N/A" and details["exp_date"] == "N/A":
        if len(all_dates) == 1:
            details["exp_date"] = all_dates[0]
        elif len(all_dates) >= 2:
            details["mfg_date"] = all_dates[0]
            details["exp_date"] = all_dates[-1]

    # Calculate status locally
    details["status"] = checkExpiryStatus(details["exp_date"])
        
    return details


def get_product_details_from_text(text: str) -> dict:
    """
    Extracts product details from a given text using the GPT-4 model and returns them as a dictionary.

    Args:
        text (str): The input text containing product information.

    Returns:
        dict: A dictionary with product details.
    """
    try:
        # Set up the completion request to parse the response into the ProductDetails model
        completion = client.beta.chat.completions.parse(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "Extract product information. CRITICAL: Provide all dates in ISO format (YYYY-MM-DD). Use real-world knowledge to correct typos. Fields: name, brand, pack_size, mfg_date, exp_date, mrp.",
                },
                {"role": "user", "content": text},
            ],
            response_format=ProductDetails,
        )

        # Parse the response (returns a Pydantic model instance)
        parsed_response = completion.choices[0].message.parsed

        # Convert the Pydantic model instance to a dictionary using model_dump()
        product_details = parsed_response.model_dump()

        # add a new key-value pair to the dictionary
        product_details["status"] = checkExpiryStatus(product_details["exp_date"])

        return product_details
    except Exception as e:
        print(f"OpenAI Error, using local fallback: {e}")
        return local_date_parser(text)


# # Example usage
# if __name__ == "__main__":
#     input_text = """Sunille chocolate, manufactured on 01/02/22, expires on 30/08/22, with a pack size of 80g. The price is Rs. 100."""
#     product_info = get_product_details_from_text(input_text)
#     print(product_info)


# # Define the response model using Pydantic
# class ProductDetails(BaseModel):
#     name: str
#     brand: str
#     pack_size: str
#     mfg_date: str
#     exp_date: str
#     mrp: str


# def get_product_details_from_text(text: str) -> dict:
#     """
#     Extracts product details from a given text using the GPT-4 model and returns them as a dictionary.

#     Args:
#         text (str): The input text containing product information.

#     Returns:
#         dict: A dictionary with product details.
#     """
#     # Set up the completion request to parse the response into the ProductDetails model
#     completion = client.beta.chat.completions.parse(
#         model="gpt-4o-2024-08-06",
#         messages=[
#             {"role": "system", "content": "Extract the product information."},
#             {"role": "user", "content": text},
#         ],
#         response_format=ProductDetails,
#     )

#     # Parse the response (returns a Pydantic model instance)
#     parsed_response = completion.choices[0].message.parsed

#     # Convert the Pydantic model instance to a dictionary
#     product_details = parsed_response.dict()

#     return product_details


# Example usage
if __name__ == "__main__":
    input_text = """['Sunille', 'Adk tntolsaly ricl cocoa"', 'v', '(roat (or Your sonses', '#Ax', '#66)', '4482uas PO LZADE Uas Lettll', 'K(ITiCcuo', 'I', 'JEZ', '~U', 'CG', 'OIC', 'JIE', 'ALZI', 'RMmkLLS ARD THRMNG', '8', '8', 'LOCAL Gornunitues', '9%', 'MIOCNiFLozg', '09 $', '2oan ZDroacok Z axeuement %br #erage adult per day', 'VAleaceeek', 'approx ? squares Of the chocolate', 'comVaadburybournville', 'Saoabn', 'SGE,;', 'Drled Swaetened Cranbarries Isg8', 'Lestoca ', 'AOZaaavour end NatunennedcerbetaeBy442 476}', 'Maradon EGOnWOlE and Nature Identes  Eavouring Substances)', 'Centalm Otno? Treo', 'Nut (Almond).', '"Relers (@ [Cocoa', 'DonoStoRon OORE NAESOOH HYGIENIG AND Dry PLACE', '0', '8enatrone novidite Khengature Tez56', '250', '0', 'Whutish tayer withour ', 'changes', 'cause produce to develop', 'Trademarks Op', 'Its fitness for Consumption', 'Mondalez Interational group Ueed undero', 'Doomuetouainn youane toc sansned nn to', 'Droduct gualty rerain the package', 'call', '1800 22 70807exalat sugge tionsoradizidiacc"', '#teto Mumbai address on pack', 'Nee WG:', '80 9', '{', 'Incla Foods Private Llrnited,', "a' Toive?", '3 0', 'Center', '4mm', ':ic. Hlo. 1001Q022002719', 'Inella Foode Privake Limited.', '73n8', '~4', '90012022001004', '622201"1384241', 'I2020B', '01/02/22', 'MRP Rs IOQ', '29/10/22', '(In"\'', '3', 't0s', '86644 ', 'Dietary', 'Solids;', 'Sugar)', 'Flvoua ', 'Flavour_', 'Ailcreoa ', 'Milka', 'Mov "', 'Nuts;', 'Soy:', 'Storage ', 'may', 'arfecting', 'license', 'Mondelez !', 'Pare .', 'Muty', '"delez ']"""
    product_info = get_product_details_from_text(input_text)
    print(product_info)
    print(type(product_info))
