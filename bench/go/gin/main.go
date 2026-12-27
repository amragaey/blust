package main

import (
	"strconv"

	"github.com/gin-gonic/gin"
)

type User struct {
	ID   int    `json:"id"`
	Name string `json:"name"`
}

func main() {
	gin.SetMode(gin.ReleaseMode)
	r := gin.New()
	r.GET("/", func(c *gin.Context) { c.String(200, "Hello, World!") })
	r.GET("/users/:id", func(c *gin.Context) {
		id, err := strconv.Atoi(c.Param("id"))
		if err != nil || id != 42 {
			c.Status(404)
			return
		}
		c.JSON(200, User{id, "Ada"})
	})
	panic(r.Run("127.0.0.1:18090"))
}
