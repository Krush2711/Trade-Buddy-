export const getStockprice = async (symbol) => {
    try {
        const responsce = await fetch(`http://127.0.0.1:8000/stock/${symbol}`);
        const data = await responsce.text();
        console.log(data)
        return Number(data);
    }
    catch (error) {
        console.error("Error fetching price : ", error)
    }
};

export const getBalace = async () => {
    try {
        const responsce = await fetch(`http://127.0.0.1:8000/check_balance`);
        const data = await responsce.text();
        console.log(data)
        return Number(data);
    }
    catch (error) {
        console.error("Error fetching price : ", error)
    }
};

export const handleBuy = async (symbol, qty, type) => {
    try {
        const response = await fetch(`http://127.0.0.1:8000/buy?symbol=${symbol}&qty=${qty}&type=${type}`,
            {
                method : "POST"
            }
        )
        
        const data = await response.json();
        console.log("BUY RESPONSE:", data);
        return data
    }
    catch (error) {
        console.error("Buyinge error", error)
}
};