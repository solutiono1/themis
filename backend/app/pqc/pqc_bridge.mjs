/**
 * Minimal stdin/stdout JSON bridge to @noble/post-quantum (FIPS 203 ML-KEM-768 & FIPS 204 ML-DSA-65).
 * Avoids native DLLs blocked by Windows Application Control and shares identical test vectors with frontend.
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const backendRoot = path.resolve(__dirname, "..", "..");
const repoRoot = path.resolve(backendRoot, "..");
const backendNoble = path.join(backendRoot, "node_modules", "@noble", "post-quantum");
const frontendNoble = path.join(repoRoot, "frontend", "node_modules", "@noble", "post-quantum");
const nobleBase = fs.existsSync(backendNoble) ? backendNoble : frontendNoble;

const { ml_dsa65 } = await import(pathToFileURL(path.join(nobleBase, "ml-dsa.js")).href);
const { ml_kem768 } = await import(pathToFileURL(path.join(nobleBase, "ml-kem.js")).href);

const inputRaw = fs.readFileSync(0, "utf8");
const req = JSON.parse(inputRaw);

const toB64 = (bytes) => Buffer.from(bytes).toString("base64");
const fromB64 = (str) => new Uint8Array(Buffer.from(str, "base64"));

let out;
switch (req.op) {
  case "keygen_mldsa": {
    const kp = ml_dsa65.keygen();
    out = { publicKey: toB64(kp.publicKey), secretKey: toB64(kp.secretKey) };
    break;
  }
  case "sign_mldsa": {
    const sig = ml_dsa65.sign(fromB64(req.messageB64), fromB64(req.secretKeyB64));
    out = { signature: toB64(sig) };
    break;
  }
  case "verify_mldsa": {
    const valid = ml_dsa65.verify(
      fromB64(req.signatureB64),
      fromB64(req.messageB64),
      fromB64(req.publicKeyB64),
    );
    out = { valid };
    break;
  }
  case "keygen_mlkem": {
    const kp = ml_kem768.keygen();
    out = { publicKey: toB64(kp.publicKey), secretKey: toB64(kp.secretKey) };
    break;
  }
  case "encapsulate_mlkem": {
    const { cipherText, sharedSecret } = ml_kem768.encapsulate(fromB64(req.publicKeyB64));
    out = { cipherText: toB64(cipherText), sharedSecret: toB64(sharedSecret) };
    break;
  }
  case "decapsulate_mlkem": {
    const sharedSecret = ml_kem768.decapsulate(fromB64(req.cipherTextB64), fromB64(req.secretKeyB64));
    out = { sharedSecret: toB64(sharedSecret) };
    break;
  }
  case "check_keys": {
    const msg = new Uint8Array(32);
    const sig = ml_dsa65.sign(msg, fromB64(req.mldsaSecretB64));
    const { cipherText, sharedSecret } = ml_kem768.encapsulate(fromB64(req.mlkemPublicB64));
    const opened = ml_kem768.decapsulate(cipherText, fromB64(req.mlkemSecretB64));
    out = {
      valid:
        ml_dsa65.verify(sig, msg, fromB64(req.mldsaPublicB64)) &&
        toB64(sharedSecret) === toB64(opened),
    };
    break;
  }
  default:
    throw new Error(`Unsupported PQC op: ${req.op}`);
}

process.stdout.write(JSON.stringify(out));
