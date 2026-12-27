use axum::{Json, Router, extract::Path, http::StatusCode, routing::get};
use serde::Serialize;

#[derive(Serialize)]
struct User {
    id: u64,
    name: &'static str,
}

async fn user(Path(id): Path<u64>) -> Result<Json<User>, StatusCode> {
    if id == 42 { Ok(Json(User { id, name: "Ada" })) } else { Err(StatusCode::NOT_FOUND) }
}

#[tokio::main(flavor = "current_thread")]
async fn main() {
    let app = Router::new().route("/", get(|| async { "Hello, World!" })).route("/users/{id}", get(user));
    let listener = tokio::net::TcpListener::bind("127.0.0.1:18090").await.unwrap();
    axum::serve(listener, app).await.unwrap();
}
