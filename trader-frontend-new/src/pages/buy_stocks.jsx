import { useState , loading} from "react";
import { handleBuy } from "../services/api";

function Stocks_trade(){
    const [quantity , setQuantity] = useState(1);
    const [symbol , setSymbol] = useState("");
    const [type , setType] = useState("");

    const handel_search = async ()=> {
        console.log("Searching for the stocks");

    }

    return(
        <div>
        <input type="text" placeholder="Enter stock name" value={symbol} onChange={ (e) => setSymbol(e.target.value)}/> 
        <br />
        <input type="number" placeholder="Quantity" value={quantity} onChange={(e) => setQuantity(e.target.value)} />
        <input type="text" placeholder="sell / buy" value={type} onChange={(e) => setType(e.target.value)} />
        <br />
        <button onClick={ ()=> handleBuy(symbol, quantity, type)} >Buy</button>
        </div>
    )
}

export default Stocks_trade
