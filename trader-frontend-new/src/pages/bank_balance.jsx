import { useState} from "react";
import { getBalace } from "../services/api";

function Balance_(){
        const [balance, setBalance] = useState(0);
        const [loading, setLoading] = useState(false);
        const [error, setError] = useState("");

    
        const check_balance = async () =>{
            console.log("getting balace..");
            setLoading(true);
            setBalance(0)

            try{
                const data = await getBalace();
                console.log(data)
    
            if (!data){
                setBalance(0)
            }
            else{
                setBalance(data)
            }
            }
            catch (err){
                setError("Somthing went wrong", err)
            }
            setLoading(false);
        };
    
    return(
       <div style={{ padding: "20px" }}>
      <button onClick={check_balance}>Check Balance</button>

      {loading && <p>Loading...</p>}
      {error && <p style={{ color: "red" }}>{error}</p>}

      {balance !== null && (
        <div>
          <h2>Your balance is:</h2>
          <p>₹{balance}</p>
        </div>
      )}
    </div>
    )

}
export default Balance_
