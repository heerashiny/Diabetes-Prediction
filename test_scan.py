import os
import sys

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' 

try:
    from app import predict_food
    print("Testing predict_food with apple.jpg")
    result = predict_food("static/images/apple.jpg")
    print("Result:", result)
except Exception as e:
    import traceback
    traceback.print_exc()
