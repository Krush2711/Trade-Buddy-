from fastapi import FastAPI
import yfinance as yf 
from database import engine
from database import Base
from sqlalchemy.orm import sessionmaker
from models import Trade, Balance, Portfolio

app = FastAPI()
Base.metadata.create_all(bind=engine)
Sessionlocal = sessionmaker(bind=engine)




@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/stock/{symbol}")
def get_stock_price(symbol : str):
    company = symbol.upper() + ".NS"
    stock = yf.Ticker(company)
    data = stock.history(period= '1d')
    if data.empty :
        return {"Enter valid stock name."}
    
    return data['Close'].iloc[-1]


@app.post("/buy")
def buy_shares(symbol : str, qty:int, type : str):
    price = (get_stock_price(symbol)) # getting pice of stock
    if price is None:
        return{"error":"Invalid stock deatils"}
    price = round(float(price), 2)
    
    quantity = qty
    type_ = type.lower()
    symbol_ = symbol.upper()
    db = Sessionlocal() 
    total_price = quantity*price
    amount = db.query(Balance).order_by(Balance.id.desc()).first()
    portfolio = db.query(Portfolio).filter(Portfolio.symbol == symbol_).first()
    
    
    if amount is None:
        curr_bal = 0
    else:
        curr_bal = amount.total_money
    
    if "buy" in type:
        if curr_bal >= (total_price):
            # insert trade 
            trade = Trade(symbol=symbol_, quantity = quantity, price = price, type=type_, t_price = total_price)
            db.add(trade)
            
            # update balance
            remaing_amout = curr_bal - total_price
            amount.total_money = remaing_amout
                         
            if portfolio is None:
                new_stock = Portfolio(symbol=symbol_, quantity=qty, avg_price = price)
                db.add(new_stock)
            else:
                old_qty = portfolio.quantity 
                old_avg = portfolio.avg_price
                
                new_qty = qty + old_qty 
                
                new_avg = ((old_qty * old_avg) + (qty * price)) / new_qty

                portfolio.quantity = new_qty
                portfolio.avg_price = new_avg
                
            db.commit()
            db.close()
            return {
                "company": symbol_,
                "total price" : total_price,
                "balance remaining" : remaing_amout
            }
        else :
            db.close()
            return {"error":"amount insufficent"}
        
    else:
        
        if portfolio is None:
            return {"error":"Stock is not owend"}
        
        if portfolio.quantity < quantity :
            return {"error":"Not enough stock owend"}
        
        portfolio.quantity = portfolio.quantity - quantity
        if portfolio.quantity  == 0:
            db.delete(portfolio)
        
        # insert trade
        trade = Trade(symbol=symbol_, quantity = quantity, price = price, type=type_, t_price = total_price)
        db.add(trade)
        
        # add balance 
        remaing_amout = curr_bal + total_price
        amount.total_money = remaing_amout
        
        db.commit()
        db.close()
        return {
                "company": symbol_,
                "total price" : total_price,
                "balance remaining" : remaing_amout
            }
            
    


@app.post('/insert_balance')
def add_balance(curr_bal : int):
    db = Sessionlocal()
    ex_amount = db.query(Balance).order_by(Balance.id.desc()).first()
    
    if ex_amount is None:
        ex_amount = 0
    else :
        ex_amount = ex_amount.total_money
    
    total_amount = curr_bal + ex_amount
    add_bal = Balance(total_money= total_amount) 
    db.add(add_bal)
    db.commit()
    db.close()
    return {
        "Total Balance":total_amount
    }


@app.get('/check_balance')
def add_balance():
    db = Sessionlocal()
    amount = db.query(Balance).order_by(Balance.id.desc()).first()
    if amount is None:
        return 0
    else:
        money = amount.total_money
        return money

