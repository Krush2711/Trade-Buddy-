import { useState , loading} from "react";
import { getStockprice } from "../services/api";


function Dashboard(){
    const [symbol, setsymbol] = useState("");
    const [price, setprice] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    const handleSearch = async () =>{
        console.log("Searchhing for the : " , symbol);
        const cleanSymbol = symbol.trim().toUpperCase();
        setLoading(true);
        setError("")
        setprice(null)
        try{
            const data = await getStockprice(cleanSymbol);
        console.log(data)

        if (!data){
            setprice("Invalid stock name")
        }
        else{
            setprice(data)
        }
        }
        catch{
            setError("Somthing went wrong")
        }
        setLoading(false);
    };

    return (
        < div style={{padding: "20px"}}>
            <h1>Trading Dashboard</h1>

            <input type="text" placeholder="Enter stock name" value={symbol} onChange={(e) => setsymbol(e.target.value)}/>
        <button onClick={handleSearch} > Search </button>
        {loading && <p>Loading...</p>}
        {error && <p style={{color:"red"}}> {error}</p>}

        {price && (
        <div>
          <h2>{symbol}</h2>
          <p>Price: ₹{price}</p>
        </div>
      )}
    </div>
 
    )
}

export default Dashboard