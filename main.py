from fastapi import FastAPI
import yfinance as yf 
from database import engine
from database import Base
from sqlalchemy.orm import sessionmaker
from models import Trade, Balance, Portfolio, Transaction
import pandas as pd 
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)
Sessionlocal = sessionmaker(bind=engine)

def get_price(symbol : str):
    company = symbol.upper() + ".NS"
    stock = yf.Ticker(company)
    data = stock.history(period= '1d')
    if data.empty :
        return {"Enter valid stock name."}
    
    return data['Close'].iloc[-1]

def your_stocks():
    db = Sessionlocal()
    data = []
    portfolio = db.query(Portfolio).all()
    for stock in portfolio:
         price = get_price(stock.symbol)
         data.append({
        "symbol": stock.symbol,
        "qty": stock.quantity,
        "avg_price": stock.avg_price,
        "curruent price": price
    })
         print(data)
    return data

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/stock/{symbol}")
def get_stock_price(symbol : str):
    company = symbol.upper() + ".NS"
    stock = yf.Ticker(company)
    data = stock.history(period= '1d')
    if data.empty :
        return None
    
    return data['Close'].iloc[-1]


@app.post("/buy")
def buy_shares(symbol : str, qty:int, type : str):
    price = (get_price(symbol)) # getting pice of stock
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
            transaction = Transaction(total_money=remaing_amout, type=f"buy {symbol_}" )
            db.add(transaction)
                         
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
        # transacction record
        remaing_amout = curr_bal + total_price
        amount.total_money = remaing_amout
        
        transaction = Transaction(total_money=remaing_amout, type=f"sell {symbol_}" )
        db.add(transaction)
        # add balance 
        
        db.commit()
        db.close()
        return {
                "company": symbol_,
                "total price" : total_price,
                "balance remaining" : remaing_amout
            }
            

@app.post('/insert_balance')
def add_balance(curr_bal: int):
    db = Sessionlocal()

    if curr_bal <= 0:
        return {"error": "Invalid amount"}

    last_balance = db.query(Balance).first()

    if last_balance is None:
        new_balance = Balance(total_money=curr_bal)
        db.add(new_balance)
        updated_balance = curr_bal
    else:
        last_balance.total_money += curr_bal
        updated_balance = last_balance.total_money

    # transaction record
    transaction = Transaction(
        total_money=curr_bal,
        type="credit"
    )
    db.add(transaction)

    db.commit()
    db.close()

    return {
        "Total Balance": updated_balance
    }

@app.get('/check_balance')
def add_balance():
    db = Sessionlocal()
    amount = db.query(Balance).order_by(Balance.id.desc()).first()
    if amount is None:
        db.close()
        return 0
    else:
        money = amount.total_money
        db.close()
        return money

@app.get('/portfolio')
def get_portfolio():
    data = your_stocks()
    return data

@app.get('/networth')
def get_networth():
    db = Sessionlocal()
    portfolio = db.query(Portfolio).all()
    total_price = 0   
    for stock in portfolio:
        name = stock.symbol
        price = get_price(name)
        qty = stock.quantity
        total_price = total_price + price*qty
    # data = your_stocks()
    return total_price
        
    