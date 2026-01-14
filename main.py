from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)

# Read data from CSV file
csv_file_path = r'C:\Users\Sajjad\Desktop\out_put__.csv'
data = pd.read_csv(csv_file_path)

df = pd.DataFrame(data)


def score_of_product(is_daraz_mall, free_shipping, product_rating, seller_rating):
    # Initial score is set to 5000
    score = 5000

    # Award 1000 additional points for products with free shipping
    if free_shipping:
        score += 1000

    # Add 5000 points for products with "Daraz Mall" status
    if is_daraz_mall:
        score += 5000

    # Calculate and add the score based on ratings and shipping performance
    rating_score = 10000 * ((0.4 * (product_rating / 5)) + (0.4 * (seller_rating / 100)))
    score += rating_score

    return score


def getting_the_top_products_Mobile(data_frame):
    data_frame['Product_Score'] = data_frame.apply(
        lambda row: score_of_product(row['Mall_Status'], row['Free_Shipping'], row['Ratings'], row['Seller_Rating']),
        axis=1)
    top_products_Mobile = data_frame.sort_values(by='Product_Score', ascending=False).head(5)
    return top_products_Mobile["Module_Data"]


def search_the_info_of_phone(query):
    # Split the query into lowercase keywords
    key_list = query.lower().split()
    # Create a copy of the DataFrame to store the results
    end_result = df.copy()

    for i, key in enumerate(key_list):
        if key == 'price':
            # Check for price-related queries
            if 'under' in key_list:
                try:
                    # Extract the price range for 'under' query
                    price_range = int(key_list[key_list.index('under') + 1])
                    # Filter results for prices under the specified limit
                    end_result = end_result[end_result['Price'] < price_range]
                except (ValueError, IndexError):
                    return "Invalid price value."
            elif 'above' in key_list:
                try:
                    # Extract the price range for 'above' query
                    price_range = int(key_list[key_list.index('above') + 1])
                    # Filter results for prices above the specified limit
                    end_result = end_result[end_result['Price'] > price_range]
                except (ValueError, IndexError):
                    return "Invalid price value."
            elif 'between' in key_list:
                try:
                    # Extract lower and upper limits for 'between' query
                    lower_limit = int(key_list[key_list.index('between') + 1])
                    upper_limit = int(key_list[key_list.index('and') + 1])
                    # Filter results for prices within the specified range
                    end_result = end_result[(end_result['Price'] >= lower_limit) & (end_result['Price'] <= upper_limit)]
                except (ValueError, IndexError):
                    return "Invalid price values for between query."

        # Check for company names
        elif key in df['Brand'].str.lower().tolist():
            # Filter results for the specified brand
            end_result = end_result[end_result['Brand'].str.lower() == key]

        # Check for mall status
        elif key == 'mallstatus':
            # Filter results for products with 'Mall Status'
            end_result = end_result[end_result['Mall Status']]

        # Check for ratings
        elif key == 'ratings':
            # Check for rating-related queries
            if 'under' in key_list:
                try:
                    # Extract the ratings limit for 'under' query
                    ratings_limit = float(key_list[key_list.index('under') + 1])
                    # Filter results for ratings under the specified limit
                    end_result = end_result[end_result['Ratings'] < ratings_limit]
                except (ValueError, IndexError):
                    return "Invalid ratings value."
            elif 'above' in key_list:
                try:
                    # Extract the ratings limit for 'above' query
                    ratings_limit = float(key_list[key_list.index('above') + 1])
                    # Filter results for ratings above the specified limit
                    end_result = end_result[end_result['Ratings'] > ratings_limit]
                except (ValueError, IndexError):
                    return "Invalid ratings value."
            else:
                for kw in key_list:
                    try:
                        # Attempt to find a numeric ratings value in the keywords
                        ratings_value = float(kw)
                        # Filter results for the specified ratings value
                        end_result = end_result[end_result['Ratings'] == ratings_value]
                        # Break after finding the first numeric value
                        break
                    except ValueError:
                        pass  # Continue searching for numeric values

        # Check for free shipping
        elif key == 'freeshipping':
            # Filter results for products with free shipping
            end_result = end_result[end_result['Free Shipping']]

        # Check for seller rating
        elif key == 'sellerrating':
            # Check for seller rating-related queries
            if 'under' in key_list:
                try:
                    # Extract the seller rating limit for 'under' query
                    seller_rating_limit = int(key_list[key_list.index('under') + 1])
                    # Filter results for seller ratings under the specified limit
                    end_result = end_result[end_result['Seller Rating'] < seller_rating_limit]
                except (ValueError, IndexError):
                    return "Invalid seller rating value."
            elif 'above' in key_list:
                try:
                    # Extract the seller rating limit for 'above' query
                    seller_rating_limit = int(key_list[key_list.index('above') + 1])
                    # Filter results for seller ratings above the specified limit
                    end_result = end_result[end_result['Seller Rating'] > seller_rating_limit]
                except (ValueError, IndexError):
                    return "Invalid seller rating value."
            else:
                for kw in key_list:
                    try:
                        # Attempt to find a numeric seller rating value in the keywords
                        seller_rating_value = int(kw)
                        # Filter results for the specified seller rating value
                        end_result = end_result[end_result['Seller Rating'] == seller_rating_value]
                        # Break after finding the first numeric value
                        break
                    except ValueError:
                        pass  # Continue searching for numeric values

    # Return the filtered results
    return end_result


def display_search_summary(search_query, search_results):
    # Get the number of products in the search results
    num_items_found = search_results.shape[0]

    # Calculate the average ratings and average price of the products
    average_product_ratings = search_results['Ratings'].mean()
    average_product_price = search_results['Price'].mean()

    # Count the total number of products with free shipping and Daraz Mall status
    total_products_with_free_shipping = search_results['Free Shipping'].sum()
    total_products_with_mall_status = search_results['Mall Status'].sum()

    # Retrieve the top products based on the provided search results
    top_products = getting_the_top_products_Mobile(search_results)

    # Return the search summary information
    return num_items_found, average_product_ratings, average_product_price, total_products_with_free_shipping, total_products_with_mall_status, top_products


# Example route to render the dashboard.html template
@app.route('/', methods=['GET', 'POST'])
def render_dashboard():
    user_query = None  # Initialize user_query variable
    total_listings = 0
    avg_price = 0
    avg_ratings = 0
    avg_reviews = 0
    total_questions = 0
    top_products = []

    if request.method == 'POST':
        user_query = request.form.get('query')
        search_results = search_the_info_of_phone(user_query)
        total_listings, avg_price, avg_ratings, avg_reviews, total_questions, top_products = display_search_summary(
            user_query, search_results
        )

    return render_template('dashboard_template.html',
                           total_listings=total_listings,
                           avg_price=avg_price,
                           avg_ratings=avg_ratings,
                           avg_reviews=avg_reviews,
                           total_questions=total_questions,
                           top_products=top_products,
                           user_query=user_query)


if __name__ == '__main__':
    app.run(debug=True, threaded=True)
