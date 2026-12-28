resource "aws_instance" "web" {
  tags = {
    Name = "web"
  }
}
